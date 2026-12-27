from playwright.sync_api import sync_playwright
import sys,json,base64,time
from pathlib import Path
static=sys.argv[1]=='--static'
if static:
 from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
 from threading import Thread
 from functools import partial
 handler=partial(SimpleHTTPRequestHandler,directory=str(Path(__file__).parent/'web'))
 server=ThreadingHTTPServer(('127.0.0.1',0),handler)
 Thread(target=server.serve_forever,daemon=True).start()
 site='http://127.0.0.1:'+str(server.server_port)+'/'
else:site=sys.argv[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 p=b.new_page(viewport={'width':1300,'height':920})
 errors=[]
 p.on('pageerror',lambda e: errors.append(str(e)))
 if static:
  p.on('console',lambda msg:print(msg.text[:150]) if msg.type=='error' else None)
  p.on('requestfailed',lambda req:print(req.failure))
 calls=[]
 def connect(socket):
  conn={'frames':[],'ws':socket}
  if static:
   assert socket.url.startswith('wss://generativelanguage.googleapis.com/ws/')
   assert socket.url.endswith('?key=test-key')
  calls.append(conn)
  def receive(raw):
   m=json.loads(raw)
   if 'key' in m:
    assert m['key']=='test-key'
    conn['auth']=True
   elif 'setup' in m:
    assert bool(conn.get('auth')) != static
    assert m['setup']['model']=='models/gemini-4-live-translate'
    conn['target']=m['setup']['generationConfig']['translationConfig']['targetLanguageCode']
    socket.send(json.dumps({'setupComplete':{}}))
   elif 'audio' in m['realtimeInput']:
    a=m['realtimeInput']['audio']
    assert a['mimeType']=='audio/pcm;rate=16000'
    conn['frames'].append((time.monotonic(),len(base64.b64decode(a['data']))))
    if len(conn['frames'])==1:socket.send(json.dumps({'serverContent':{'inputTranscription':{'text':'Welcome'}}}))
   else:
    assert m['realtimeInput']['audioStreamEnd']
    socket.send(json.dumps({'serverContent':{'outputTranscription':{'text':' پایان'},'turnComplete':True}}))
  socket.on_message(receive)
 p.route_web_socket('**/*',connect)
 if static:
  p.on('request',lambda r:errors.append(r.url) if r.url.startswith(site) and r.method!='GET' else None)
 def translate(route):
  if static:
   assert route.request.url=='https://generativelanguage.googleapis.com/v1beta/interactions'
   assert route.request.headers.get('x-goog-api-key')=='test-key'
   assert route.request.headers.get('content-type')=='application/json'
   assert 'api-revision' not in route.request.headers
   assert route.request.post_data_json['store'] is False
  raw=json.dumps({'translation':'تصحیح شد'})
  route.fulfill(json={'steps':[{'type':'model_output','content':[{'type':'text','text':raw}]}]})
 p.route('**/interactions',translate)
 p.set_default_timeout(6000)
 p.goto(site)
 p.click('#settings')
 assert p.is_visible('#directNotice')==static
 p.fill('#key','test-key')
 p.click('#test')
 p.wait_for_selector('text=Connected.',state='visible')
 p.click('#setup .primary')
 p.evaluate("""() => {
 navigator.mediaDevices.getDisplayMedia=async()=>{
 const ac=new AudioContext(), out=ac.createMediaStreamDestination(),osc=ac.createOscillator()
 osc.connect(out);osc.start()
 const stream=document.createElement('canvas').captureStream(5)
 stream.addTrack(out.stream.getAudioTracks()[0]);return stream
 }
 }""")
 p.click('#start')
 p.wait_for_selector('#rows .passage, #toast:not([hidden])')
 assert p.is_hidden('#toast'),p.inner_text('#toast')
 assert calls[-1]['target']=='fa'
 def event(**kw):calls[-1]['ws'].send(json.dumps({'serverContent':kw}))
 event(inputTranscription={'text':' back to the course.'},outputTranscription={'text':'به دوره'})
 p.wait_for_selector('text=به دوره')
 event(outputTranscription={'text':' خوش برگشتید.'},turnComplete=True)
 event(inputTranscription={'text':'Today we will review the first lesson.'},outputTranscription={'text':'امروز درس اول را مرور می‌کنیم.'},turnComplete=True)
 event(inputTranscription={'text':'Please open your workbook'},outputTranscription={'text':'لطفاً کتاب کارتان را باز کنید'})
 p.wait_for_selector('text=Please open your workbook')
 p.wait_for_timeout(1200)
 p.screenshot(path='/tmp/livepreview.png')
 frames=calls[-1]['frames']
 assert len(frames)>=8 and all(n==3200 for _,n in frames)
 print('Mean browser frame interval, ms:',round((frames[-1][0]-frames[0][0])*1000/(len(frames)-1)))
 p.get_by_text('Edit',exact=True).last.click()
 p.fill('.edit','Open the workbook')
 event(inputTranscription={'text':'Page two'},outputTranscription={'text':'صفحه دو'})
 assert p.locator('.edit').input_value()=='Open the workbook'
 p.click('text=Retranslate')
 p.wait_for_selector('text=تصحیح شد')
 calls[-1]['ws'].send(json.dumps({'goAway':{'timeLeft':'30s'}}))
 p.locator('.streaming .passage').filter(has_text='Welcome').first.wait_for()
 assert len(calls)==3
 p.click('#start')
 p.wait_for_selector('text=Stopped')
 p.wait_for_selector('text=پایان')
 p.click('#clear');p.click('#discard');p.click('#swap');p.click('#start')
 p.wait_for_selector('text=Welcome')
 assert calls[-1]['target']=='en'
 p.click('#start');p.wait_for_selector('text=Stopped')
 p.click('#clear');p.click('#discard')
 assert p.locator('#to option').count()==79
 p.select_option('#from','fr')
 p.select_option('#to','ar')
 p.select_option('#source','mic')
 p.evaluate("""() => {
 navigator.mediaDevices.getUserMedia=async constraints=>{
  window.constraints=constraints
  const ac=new AudioContext(), dest=ac.createMediaStreamDestination(), osc=ac.createOscillator()
  osc.connect(dest);osc.start()
  window.micStream=dest.stream
  return dest.stream
 }
 navigator.mediaDevices.getDisplayMedia=()=>{throw Error('wrong capture source')}
 }""")
 p.click('#start')
 p.locator('.streaming .passage').filter(has_text='Welcome').wait_for()
 assert calls[-1]['target']=='ar' and p.evaluate('window.constraints.video===false')
 event(outputTranscription={'text':'مرحبا'})
 p.locator('.passage[lang=ar][dir=rtl]').wait_for()
 p.click('#start')
 p.wait_for_selector('text=Stopped')
 assert p.evaluate("window.micStream.getAudioTracks()[0].readyState==='ended'")
 p.select_option('#chatFrom','ja')
 p.select_option('#chatTo','pt-BR')
 p.fill('#input','こんにちは')
 p.click('#translate')
 p.locator('#output[lang=pt-BR]').wait_for()
 for w in [1300,1050,900,650,390]:
  p.set_viewport_size({'width':w,'height':920})
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),w
  if w==1300:p.screenshot(path='/tmp/general.png')
 assert not errors,errors
 print('Live setup, 16kHz frames, both directions, transcript deltas, editing, renewal and final drain passed.')
 b.close()
