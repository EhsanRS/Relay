from pathlib import Path
import base64,json
def asset(name):
 return (Path('web')/name).read_text()
page=asset('index.html').replace('<link rel="stylesheet" href="style.css">','<style>'+asset('style.css')+'</style>')
page=page.replace('logo.svg','data:image/svg+xml;base64,'+base64.b64encode(asset('logo.svg').encode()).decode())
script=asset('live.js')+'\n;'+asset('app.js').replace("await ctx.audioWorklet.addModule('audio.js')","const moduleUrl=URL.createObjectURL(new Blob(["+json.dumps(asset('audio.js'))+"],{type:'text/javascript'}));try{await ctx.audioWorklet.addModule(moduleUrl)}finally{URL.revokeObjectURL(moduleUrl)}")
page=page.replace('<script defer src="live.js"></script>','').replace('<script defer src="app.js"></script>','').replace('</body>','<script>'+script+'</script></body>')
Path('../Relay.html').write_text(page,encoding='utf-8')
