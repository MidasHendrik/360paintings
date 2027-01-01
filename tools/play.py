"""Plays through everything with a simulated phone: scan, scroll, step inside, walk, look, back. python3 tools/play.py [address]"""
import subprocess,sys,time,os
from playwright.sync_api import sync_playwright
url=sys.argv[1] if len(sys.argv)>1 else None;srv=None;os.makedirs('out',exist_ok=True)
if not url: srv=subprocess.Popen(['node','dev.mjs','8199']);time.sleep(1);url='http://localhost:8199'
err=[]
try:
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        def page(u,**k):
            g=b.new_context(ignore_https_errors=True,**k).new_page();g.set_default_timeout(90000);g.on('pageerror',lambda e:err.append(str(e)));g.on('console',lambda m:err.append(m.text) if m.type=='error' else None);g.goto(url+u);return g
        tv=page('/?quality=5',viewport={'width':1280,'height':720});tv.wait_for_function('__pw.remote&&__pw.remote.code');code=tv.evaluate('__pw.remote.code');tv.wait_for_timeout(1200);tv.screenshot(path='out/t_menu.png')
        ph=page('/k?c='+code,viewport={'width':390,'height':780},has_touch=True,is_mobile=True,device_scale_factor=2);ph.wait_for_function("__k.cur==='pList'");ph.wait_for_timeout(600);ph.screenshot(path='out/t_phone1.png')
        cd=ph.context.new_cdp_session(ph);T=lambda t,*pts:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y,'id':i} for x,y,i in pts]})
        # the phone stands upright here, the page lies on its side: up in the page is to the right on the glass
        T('touchStart',(110,300,1))
        for i in range(1,8): T('touchMove',(110+i*13,300,1));ph.wait_for_timeout(30)
        tv.wait_for_timeout(500);print('row follows the finger, halfway:',round(tv.evaluate('__pw.row'),2),'phone',round(ph.evaluate('__k.at'),2));tv.screenshot(path='out/t_half.png')
        for i in range(8,12): T('touchMove',(110+i*13,300,1));ph.wait_for_timeout(30)
        T('touchEnd');tv.wait_for_function('__pw.sel===1&&__pw.row===1');assert not tv.locator('#join').is_visible();tv.wait_for_timeout(900);tv.screenshot(path='out/t_menu2.png');ph.screenshot(path='out/t_phone2.png');print('swipe on the phone changes the painting, QR code gone')
        T('touchStart',(250,300,1));T('touchMove',(230,300,1));ph.wait_for_timeout(16);T('touchMove',(200,300,1));T('touchEnd');tv.wait_for_function('__pw.sel===0');print('a short flick works too');T('touchStart',(150,300,1));T('touchMove',(180,300,1));ph.wait_for_timeout(16);T('touchMove',(210,300,1));T('touchEnd');tv.wait_for_function('__pw.sel===1&&__pw.row===1')
        worlds=tv.evaluate('document.querySelectorAll(".work").length')
        ids=tv.evaluate("[...document.querySelectorAll('.work')].map(e=>e.alt)");only=os.environ.get('ONLY') # ONLY=Hokusai: just that one, after the first two
        for n in [1,0]+[k for k in range(2,worlds) if not only or only in ids[k]]:
            if n>1: tv.evaluate("n=>{const g=()=>{if(__pw.sel<n)dispatchEvent(new KeyboardEvent('keydown',{code:'ArrowDown'}))};for(let i=0;i<20;i++)g()}",n);ph.wait_for_function('__k.sel===%d'%n);ph.wait_for_timeout(900)
            if n==0: tv.evaluate("dispatchEvent(new KeyboardEvent('keydown',{code:'ArrowUp'}))");ph.wait_for_function('__k.sel===0');ph.wait_for_timeout(700)
            t=time.time();ph.tap('#enter');tv.wait_for_timeout(1500);tv.screenshot(path=f'out/t_grow{n}.png')
            if n==1: ph.screenshot(path='out/t_phone3.png')
            tv.wait_for_function("__pw.mode==='play'");ph.wait_for_function("__k.cur==='play'");print('inside after %.1fs'%(time.time()-t));tv.wait_for_timeout(700);tv.screenshot(path=f'out/t_fade{n}.png');tv.wait_for_timeout(4500)
            pos=lambda:[round(v,2) for v in tv.evaluate('__pw.pos')];a=pos()
            # phone upright, page drawn sideways: x along the long side is y on the glass
            T('touchStart',(150,180,1));T('touchMove',(212 if n==0 else 90,180,1));tv.wait_for_timeout(4000);[tv.wait_for_timeout(700) for _ in range(30) if max(abs(pos()[0]-a[0]),abs(pos()[1]-a[1]))<.35];T('touchStart',(212 if n==0 else 90,180,1),(150,600,2));T('touchMove',(212 if n==0 else 90,180,1),(150,655,2));tv.wait_for_timeout(2500);[tv.wait_for_timeout(700) for _ in range(20) if pos()[3]>a[3]-.15];ph.screenshot(path=f'out/t_sticks{n}.png');T('touchEnd');c=pos();print('walked and looked',a,'>',c);tv.wait_for_timeout(1500);d=pos();tv.wait_for_timeout(1500);print('stands still after letting go',abs(pos()[3]-d[3])<.02);tv.screenshot(path=f'out/t_in{n}.png')
            assert max(abs(c[1]-a[1]),abs(c[0]-a[0]))>.3 and c[3]<a[3]-.1
            ph.tap('#home',force=True) if False else None
            box=ph.locator('#back').bounding_box();ph.touchscreen.tap(box['x']+box['width']/2,box['y']+box['height']/2);tv.wait_for_function("__pw.mode==='menu'");ph.wait_for_function("__k.cur==='pList'");print('back in the gallery');ph.wait_for_timeout(500)
        ph.set_viewport_size({'width':780,'height':390});ph.wait_for_timeout(500);ph.screenshot(path='out/t_phone_wide.png')
        ph.context.close();b.close()
finally:
    if srv: srv.kill()
print('errors:',err or 'none')
