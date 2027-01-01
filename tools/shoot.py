# python3 tools/shoot.py world [--frames n dt view] [name:x,z,yaw,pitch[,eye] ...]   pictures, or a series of frames for measuring movement
import sys,time,base64,os,glob;from playwright.sync_api import sync_playwright
a=sys.argv[1:];world=a.pop(0);fr=None
if a and a[0]=='--frames': fr=(int(a[1]),float(a[2]));a=a[3:]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page(viewport=dict(zip(('width','height'),map(int,os.environ.get('SIZE','1280x800').split('x')))))
    if os.environ.get('OPT'): pg.add_init_script('globalThis.__opt='+os.environ['OPT']) # try variants: OPT='{"len":3}' python3 tools/shoot.py ...
    pg.on('console',lambda m:print('LOG',m.text[:700]) if 'useProgram' not in m.text and m.type in('error','warning') and 'Driver Message' not in m.text else None);pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto('file://'+os.getcwd()+'/out/index.html?quality=2&fast'+('&raw' if os.environ.get('RAW') else ''));t=time.time();pg.evaluate("w=>{window.__done=0;__pw.open(w).then(()=>{__pw.still();window.__done=1})}",world)
    pg.wait_for_function('window.__done',timeout=280000);print('built in %.1fs'%(time.time()-t))
    def grab(f,dt): open(f,'wb').write(base64.b64decode(pg.evaluate("d=>{__pw.draw(d);return __pw.R.domElement.toDataURL('image/jpeg',.92)}",dt).split(',')[1]))
    for v in a or [world]:
        n,_,r=v.partition(':')
        if r: pg.evaluate("a=>__pw.at(...a)",[float(x) for x in r.split(',')])
        pg.evaluate("__pw.draw(3)")
        if fr:
            d='out/m/'+n;os.makedirs(d,exist_ok=True);[os.remove(f) for f in glob.glob(d+'/*')]
            for i in range(fr[0]): grab(f'{d}/{i:03}.jpg',fr[1])
        else: grab(f'out/{n}.jpg',.016)
        print(n,pg.evaluate("()=>{const i=__pw.info;return i.calls+' calls, '+i.tris+' tris'}"))
    b.close()
