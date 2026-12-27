// Run segmentation on the audio thread so background tab timers do not split speech.
class Clips extends AudioWorkletProcessor {
 constructor(){
  super()
  this.samples=new Int16Array(sampleRate*11)
  this.head=new Int16Array(Math.floor(sampleRate*.25))
  this.pos=this.length=this.quiet=this.tick=this.peak=0
  this.port.onmessage=()=>{this.finish();this.done=true;this.port.postMessage({done:true})}
 }
 finish(){
  if(this.length>this.head.length+sampleRate*.075){
   const pcm=this.samples.slice(0,this.length)
   this.port.postMessage({pcm,rate:sampleRate},[pcm.buffer])
  }
  this.length=this.quiet=0
 }
 process(inputs){
  if(this.done)return false
  const block=inputs[0]?.[0]
  if(!block)return true
  let sum=0
  for(const x of block)sum+=x*x
  const rms=Math.sqrt(sum/block.length)
  this.peak=Math.max(this.peak,rms)
  this.tick+=block.length
  if(this.tick>=sampleRate*.08){this.port.postMessage({level:this.peak});this.tick=this.peak=0}
  const voiced=rms>.0025
  if(!this.length && voiced){
   this.samples.set(this.head.subarray(this.pos))
   this.samples.set(this.head.subarray(0,this.pos),this.head.length-this.pos)
   this.length=this.head.length
   this.head.fill(0);this.pos=0
  }
  for(const x of block){
   const n=Math.max(-32768,Math.min(32767,Math.round(x*32767)))
   if(this.length)this.samples[this.length++]=n
   else{this.head[this.pos]=n;this.pos=(this.pos+1)%this.head.length}
  }
  if(this.length){
   this.quiet=voiced?0:this.quiet+block.length
   const gap=this.length>sampleRate*8 ? .14 : this.length>sampleRate*6 ? .32 : .68
   if(this.length>=sampleRate*10 || (this.quiet>sampleRate*gap && this.length>sampleRate*2.6))this.finish()
  }
  return true
 }
}
registerProcessor('clips',Clips)

// Live Translate takes little-endian 16 kHz PCM in 100 ms frames.
class LiveFrames extends AudioWorkletProcessor {
 constructor(){
  super()
  this.frame=new Int16Array(1600)
  this.used=this.peak=0
  this.port.onmessage=()=>{
   if(this.used)this.send()
   this.done=true
   this.port.postMessage({done:true})
  }
 }
 send(){
  const pcm=this.frame.slice(0,this.used)
  this.port.postMessage({pcm,level:this.peak},[pcm.buffer])
  this.used=this.peak=0
 }
 process(inputs){
  if(this.done)return false
  const samples=inputs[0]?.[0]
  if(samples)for(const x of samples){
   this.peak=Math.max(this.peak,Math.abs(x))
   this.frame[this.used++]=Math.max(-32768,Math.min(32767,Math.round(x*32767)))
   if(this.used===1600)this.send()
  }
  return true
 }
}
registerProcessor('live-frames',LiveFrames)
