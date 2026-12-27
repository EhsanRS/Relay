// One transport per capture. The launcher forwards only to Google's Live API.
// In the browser-only build the user connects directly with a personal key.
function liveSocket(cfg,targetCode,onEvent,onClose){
 const ws=new WebSocket(local?'ws://'+location.host+'/live':
  'wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent?key='+encodeURIComponent(cfg.key))
 ws.binaryType='arraybuffer'
 const send=obj=>ws.send(JSON.stringify(obj))
 const timeout=setTimeout(()=>ws.close(4000,'Setup timeout'),18000)
 ws.onopen=()=>{
  if(local)send({key:cfg.key})
  const setup={
   model:'models/gemini-4-live-translate',
   inputAudioTranscription:{},outputAudioTranscription:{},
   generationConfig:{responseModalities:['AUDIO'],
    speechConfig:{voiceConfig:{prebuiltVoiceConfig:{voiceName:'Kore'}}},
    translationConfig:{targetLanguageCode:targetCode,echoTargetLanguage:false}}
  }
  if(cfg.terms)setup.systemInstruction={parts:[{text:'Use these names and preferred translations for this session: '+cfg.terms}]}
  send({setup})
 }
 ws.onmessage=e=>{
  let msg
  try{msg=JSON.parse(typeof e.data==='string'?e.data:new TextDecoder().decode(e.data))}
  catch{ws.close(4001,'Invalid response');return}
  if(msg.setupComplete)clearTimeout(timeout)
  if(msg.error){ws.close(4002,'Live API error');return}
  onEvent(msg)
 }
 ws.onclose=e=>{clearTimeout(timeout);onClose(e.code)}
 return ws
}
function liveError(code){
 if([1008,4002].includes(code))return 'Google declined the Live session. Check your key, model access and quota, or select Short clips.'
 return 'Live connection failed. Check your network or select Short clips.'
}
function checkLive(cfg){
 return new Promise((resolve,reject)=>{
  const ws=liveSocket(cfg,to,msg=>{
   if(msg.setupComplete){resolve();ws.close(1000)}
  },code=>reject(Error(liveError(code))))
 })
}
function finishRow(r){
 r.streaming=false
 if(!r.target)r.error='No translation received.'
 draw(r)
}
function seal(s){
 for(const r of s.pending||[])finishRow(r)
 s.pending=[]
 s.nextSource=s.nextTarget=s.inputDone=s.outputDone=false
}
const words=new Intl.Segmenter(undefined,{granularity:'word'})
function sentenceEnds(text){
 const ends=[]
 for(const m of text.matchAll(/[.?!؟。۔]+[»”’"')\]]*/gu)){
  const end=m.index+m[0].length
  if(m[0]==='.'){
   if(/\p{N}/u.test(text[m.index-1]||'')&&/\p{N}/u.test(text[end]||''))continue
   if(/(?:^|\s)(?:Mr|Mrs|Ms|Dr|Prof|St|e\.g|i\.e|[A-Z])$/u.test(text.slice(0,m.index)))continue
   if(/[a-z]/.test(text[end]||''))continue
  }
  ends.push(end)
 }
 return ends
}
function breakAt(text,limit){
 let count=0
 for(const part of words.segment(text)){
  if(part.isWordLike&&++count===limit){
   const after=part.index+part.segment.length
   return sentenceEnds(text).find(end=>end>=after)
  }
 }
}
function freshPassage(s,source='',target=''){
 const r=append({at:time(elapsed),streaming:true,source,target,anchor:0,translated:0})
 s.pending.push(r)
 return r
}
function joinDelta(text,delta,between){
 if(!delta)return text
 const gap=between&&text&&!/\s$/u.test(text)&&!/^([\s.?!؟،,;:])/u.test(delta)
 return text+(gap?' ':'')+delta
}
function captions(s,c){
 const incoming=c.inputTranscription, outgoing=c.outputTranscription
 const pending=s.pending??=[]
 if(!pending.length&&!incoming?.text&&!outgoing?.text)return
 if(!pending.length)freshPassage(s)
 let last=pending.at(-1)
 if(incoming?.text){
  last.source=joinDelta(last.source,incoming.text,s.nextSource)
  s.nextSource=false
 }
 // A translation may trail the speaker by one or more sentences. Give it
 // to the oldest unfinished row first. Completed turns provide alignment
 // points even if the two languages punctuate the same phrase differently.
 const first=pending[0]
 if(outgoing?.text){
  first.target=joinDelta(first.target,outgoing.text,s.nextTarget)
  s.nextTarget=false
 }
 if(incoming?.finished)s.inputDone=true
 if(outgoing?.finished)s.outputDone=true
 const turn=c.turnComplete||c.interrupted||s.inputDone&&s.outputDone
 // A single packet can contain the period and part of the next sentence.
 // Wait for the next word before committing a trailing dot (e.g. 3.14).
 while(last.source){
  const cut=breakAt(last.source,config.limit)
  if(!cut||!last.source.slice(cut).trim())break
  const rest=last.source.slice(cut).trimStart()
  last.source=last.source.slice(0,cut)
  last.need=Math.max(1,sentenceEnds(last.source.slice(last.anchor)).length)
  last=freshPassage(s,rest)
 }
 while(pending.length>1){
  const old=pending[0]
  const ends=sentenceEnds(old.target.slice(old.translated))
  let end=ends[old.need-1]
  if(end===undefined&&!turn)break
  const split=end===undefined?old.target.length:old.translated+end
  const tail=old.target.slice(split).trimStart()
  old.target=old.target.slice(0,split)
  pending.shift()
  pending[0].target=tail+pending[0].target
  finishRow(old)
 }
 for(const r of pending)draw(r)
 if(turn){
  s.nextSource=s.nextTarget=true
  s.inputDone=s.outputDone=false
  if(breakAt(last.source,config.limit)||c.interrupted)seal(s)
  else{
   last.anchor=last.source.length
   last.translated=last.target.length
  }
 }
}
function liveStatus(s,value){
 s.state=value
 if(session===s)update()
}
function liveConnect(s){
 liveStatus(s,s.tries?'Reconnecting':'Connecting')
 const ws=s.ws=liveSocket(s.cfg,to,msg=>{
  if(s.ws!==ws||s!==session)return
  if(msg.setupComplete){
   s.ready=true
   liveStatus(s,'Streaming')
   for(const audio of s.backlog)ws.send(audio)
   s.backlog=[]
   if(s.stopping&&s.flushed)endLive(s)
  }
  if(msg.serverContent){
   captions(s,msg.serverContent)
   if(s.stopping&&s.flushed&&msg.serverContent.turnComplete)finish(s)
  }
  if(msg.goAway&&!s.stopping){
   notify('Renewing the Live session. Check the last few words after reconnecting.')
   s.renew=true
   ws.close(1000,'Renewing')
  }
 },code=>{
  if(s.ws!==ws||s!==session)return
  s.ready=false
  seal(s)
  if(s.stopping){finish(s);return}
  if(s.renew){s.renew=false;s.tries=0;liveConnect(s);return}
  if([1008,4002].includes(code)||++s.tries>2){
   notify(liveError(code));finish(s);return
  }
  liveStatus(s,'Reconnecting')
  notify('Live stream interrupted. Reconnecting… A few words may be missing.')
  setTimeout(()=>{if(session===s&&!s.stopping)liveConnect(s)},500*s.tries)
 })
}
function streamFrame(s,pcm){
 const bytes=new Uint8Array(pcm.buffer,pcm.byteOffset,pcm.byteLength)
 const audio=JSON.stringify({realtimeInput:{audio:{mimeType:'audio/pcm;rate=16000',data:btoa(String.fromCharCode(...bytes))}}})
 if(s.ready&&s.ws.readyState===1){
  if(s.ws.bufferedAmount>512000){s.ws.close(4003,'Network delayed');return}
  s.ws.send(audio)
  if(++s.sent%100===0)s.tries=0
 }else if(s.backlog.length<200)s.backlog.push(audio)
 else{notify('Live connection timed out. Restart capture.');finish(s)}
}
function endLive(s){
 s.flushed=true
 if(s.ready&&s.ws.readyState===1){
  s.ws.send(JSON.stringify({realtimeInput:{audioStreamEnd:true}}))
  liveStatus(s,'Finishing')
 }
 clearTimeout(s.drain)
 s.drain=setTimeout(()=>finish(s),5000)
}
