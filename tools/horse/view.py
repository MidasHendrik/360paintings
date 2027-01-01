"""python3 tools/horse/view.py L|M|R out.jpg [col] [head] : eight directions (or six round the head), plain"""
import sys,os,base64,io,math,subprocess;from playwright.sync_api import sync_playwright;from PIL import Image
n,out=sys.argv[1:3];col='col' in sys.argv;hd='head' in sys.argv;src=([a[3:] for a in sys.argv if a.startswith('in=')]+['out/horses.bin.gz'])[0]
js=subprocess.run(['npx','esbuild','tools/horse/view.js','--bundle','--format=iife','--log-level=error'],capture_output=True,text=True).stdout
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.on('pageerror',lambda e:print('ERR',e));g.set_content('<body></body>');g.add_script_tag(content=js)
    v=[[i*math.pi/4,.06] for i in range(8)] if not hd else [[a,e] for a,e in((0,0),(.8,.1),(-.8,.1),(1.6,.05),(-1.6,.05),(3.1,.2),(.3,.7),(-.4,-.6))]
    r=g.evaluate("([d,o])=>go(d,o)",[base64.b64encode(open(src,'rb').read()).decode(),{'w':640,'h':600,'name':n,'v':v,'col':1 if col else 0,'fit':'head' if hd else 'all','k':.46 if hd else .40}])
    W=Image.new('RGB',(4*640,1200));[W.paste(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))),(640*(i%4),600*(i//4))) for i,u in enumerate(r)];W.save(out,quality=92);b.close()
