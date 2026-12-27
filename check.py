from playwright.sync_api import sync_playwright
import sys,base64,json,time
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 p=b.new_page(viewport={'width':1300,'height':920})
 errors=[]
 p.on('pageerror',lambda e: errors.append(str(e)))
 p.on('console',lambda e: print(e.text[:180]) if e.type=='error' else None)
 audios=[]
 def api(route):
  assert 'api-revision' not in route.request.headers
  req=route.request.post_data_json
  if len(req['input'])==2:
   audio=base64.b64decode(req['input'][1]['data'])
   assert audio[:4]==b'RIFF' and len(audio)>12000
   audios.append(audio)
   if len(audios)==1:return route.fulfill(status=429,body='{}')
  raw=json.dumps({'transcript':'Testing audio','translation':'خوش آمدید'})
  route.fulfill(json={'steps':[{'type':'model_output','content':[{'type':'text','text':raw}]}]})
 p.route('**/interactions',api)
 p.set_default_timeout(6500)
 if sys.argv[1]=='http://localhost/portable':p.route(sys.argv[1],lambda route:route.fulfill(path='Relay.html',content_type='text/html; charset=utf-8'))
 p.goto(sys.argv[1])
 p.screenshot(path='/tmp/first.png')
 p.click('#sample')
 p.screenshot(path='/tmp/sample.png')
 p.click('#sample')
 p.click('#start')
 p.fill('#key','test-key')
 p.select_option('#engine','clips')
 p.click('#test')
 p.wait_for_selector('text=Connected.',state='visible')
 p.click('#setup .primary')
 p.fill('#input','hello')
 p.press('#input','Control+Enter')
 p.wait_for_selector('#output[lang=fa]')
 p.click('#chatSwap')
 p.click('#translate')
 p.wait_for_selector('#output[lang=en]:not(.placeholder)')
 p.evaluate("""() => {
 navigator.mediaDevices.getDisplayMedia=async()=>{
 const ac=new AudioContext(), out=ac.createMediaStreamDestination(),osc=ac.createOscillator()
 window.ac=ac
 osc.connect(out);osc.start();osc.stop(ac.currentTime+1)
 const stream=document.createElement('canvas').captureStream(5)
 stream.addTrack(out.stream.getAudioTracks()[0]);return stream
 }
 }""")
 p.click('#start')
 p.wait_for_selector('text=Retry')
 p.get_by_role('button', name='Retry',exact=True).click()
 p.wait_for_selector('text=Testing audio')
 p.click('#start')
 p.wait_for_selector('text=Stopped')
 p.click('#start')
 p.wait_for_timeout(650)
 p.click('#start')
 p.locator('.row .passage').nth(3).wait_for()
 assert len(audios)==3
 p.get_by_text('Edit',exact=True).first.click()
 p.fill('.edit','Welcome to class')
 p.click('text=Retranslate')
 p.wait_for_selector('text=Welcome to class')
 with p.expect_download() as info:p.click('#export')
 data=info.value.path().read_text(encoding="utf-8-sig")
 assert 'Welcome to class' in data and 'خوش آمدید' in data
 p.click('#clear');p.click('#discard');p.click('#swap');p.click('#sample')
 assert p.locator('.passage').first.get_attribute('dir')=='rtl'
 assert not errors,errors
 print('Capture, WAV, error recovery, stop flush, editing, export, chat and swap passed.')
 b.close()
