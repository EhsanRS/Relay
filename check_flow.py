from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 p=b.new_page(viewport={'width':1300,'height':920},reduced_motion='no-preference')
 errors=[]
 p.on('pageerror',lambda e: errors.append(str(e)))
 p.goto(sys.argv[1])
 p.click('#settings')
 assert p.input_value('#limit')=='40'
 p.fill('#key','test-only')
 p.fill('#limit','5')
 p.click('#setup .primary')
 p.evaluate("""() => {
 window.testStream={}
 window.emit=(a='',b='',end=false)=>captions(testStream,{inputTranscription:{text:a},outputTranscription:{text:b},turnComplete:end})
 window.resetFlow=()=>{seal(testStream);clear()}
 }""")
 def emit(a='',t='',end=False):
  p.evaluate('args=>emit(...args)',[a,t,end])
 def read():
  return p.evaluate('()=>rows.map(r=>[r.source,r.target])')
 emit('Hello everyone.','سلام به همه.',True)
 emit('The answer is 3.14 for this test')
 assert len(read())==1
 emit('. Here is another example. We can keep going.')
 assert [r[0] for r in read()]==['Hello everyone. The answer is 3.14 for this test.', 'Here is another example. We can keep going.'],read()
 emit('','پاسخ این آزمون ۳٫۱۴ است. یک مثال دیگر. ادامه می‌دهیم.',True)
 assert [r[1] for r in read()]==['سلام به همه. پاسخ این آزمون ۳٫۱۴ است.','یک مثال دیگر. ادامه می‌دهیم.'],read()
 p.evaluate('resetFlow()')
 emit('One two three four five. Six seven eight nine ten. Eleven.','اول. دوم. سوم.')
 assert read()==[['One two three four five.','اول.'],['Six seven eight nine ten.','دوم.'],['Eleven.','سوم.']],read()
 p.evaluate('resetFlow()')
 emit('یک دو سه چهار پنج؟ شش هفت هشت نه ده. آخر','One? Two. Last')
 assert len(read())==3,read()
 p.evaluate('resetFlow()')
 history=p.evaluate("""async () => {
 const src='This sentence appears in one response but should be revealed gradually on screen.'
 const dst='این جمله به صورت تدریجی نمایش داده می‌شود.'
 emit(src,dst,true)
 const progress=[]
 for(let i=0;i<35;i++){
  await new Promise(requestAnimationFrame)
  progress.push([...document.querySelectorAll('.passage')].map(e=>e.textContent.length))
 }
 return progress
 }""")
 for i in [0,1]:
  counts=[x[i] for x in history]
  assert len(set(counts))>3 and counts==sorted(counts),history
 assert p.locator('.passage').all_text_contents()==read()[0]
 p.emulate_media(reduced_motion='reduce')
 p.evaluate("resetFlow();emit('One two three four five.','یک دو سه چهار پنج.')")
 assert p.locator('.passage').all_text_contents()==read()[0]
 assert not errors,errors
 print('Passed word thresholds, inline punctuation, late translation, multiple breaks, Persian, progressive rendering and reduced motion.')
 b.close()
