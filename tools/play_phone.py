"""The site on a phone without a big screen, upright and sideways: swipe, step inside, walk and look with two thumbs, back. python3 tools/play_phone.py [address] [painting]"""
import subprocess,sys,time,os;from playwright.sync_api import sync_playwright
url=sys.argv[1] if len(sys.argv)>1 and sys.argv[1].startswith('http') else None;world=sys.argv[-1] if len(sys.argv)>1 and not sys.argv[-1].startswith('http') else 'kandinsky';srv=None
if not url: srv=subprocess.Popen(['node','dev.mjs','8198']);time.sleep(1);url='http://localhost:8198'
err=[]
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for name,(w,h) in dict(upright=(390,760),sideways=(844,390),small=(375,553)).items():
        g=b.new_context(viewport={'width':w,'height':h},screen={'width':w,'height':h},has_touch=True,is_mobile=True,device_scale_factor=2).new_page();g.set_default_timeout(120000);g.on('pageerror',lambda e:err.append(str(e)));g.on('console',lambda m:err.append(m.text) if m.type=='error' else None);g.goto(url+'/?quality=5');g.wait_for_timeout(1500)
        cd=g.context.new_cdp_session(g);up=h>w;G=(lambda x,y:(w-y,x)) if up else (lambda x,y:(x,y));L,S=max(w,h),min(w,h)
        T=lambda t,*pts:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':G(x,y)[0],'y':G(x,y)[1],'id':i} for x,y,i in pts]})
        shot=lambda n:(g.screenshot(path=f'out/p_{name}_{n}.png'))
        shot('menu');T('touchStart',(L*.7,S*.8,1))
        for i in range(1,9): T('touchMove',(L*.7,S*.8-i*S*.06,1));g.wait_for_timeout(25)
        T('touchEnd');g.wait_for_timeout(1300);assert g.evaluate('__pw.sel')==1,g.evaluate('__pw.sel');assert g.evaluate('__pw.mode')=='menu'
        n=g.evaluate("id=>[...document.querySelectorAll('.work')].findIndex(e=>e.dataset.id===id)",world);g.evaluate("n=>document.querySelectorAll('#names button')[n].click()",n);g.wait_for_timeout(1500);shot('menu2')
        # everything in sight?
        out=g.evaluate("()=>['#names','#enter'].map(q=>{const r=document.querySelector(q).getBoundingClientRect();return r.left>=-1&&r.top>=-1&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1})");assert all(out),out
        B=lambda q:(lambda r:(r['x']+r['width']/2,r['y']+r['height']/2))(g.locator(q).bounding_box())
        g.touchscreen.tap(*B('#enter'));g.wait_for_timeout(1400);shot('grow');g.wait_for_function("__pw.mode==='play'");g.wait_for_timeout(1500);shot('in');g.wait_for_timeout(5000)
        pos=lambda:[round(v,2) for v in g.evaluate('__pw.pos')];a=pos();T('touchStart',(L*.17,S*.6,1));T('touchMove',(L*.17,S*.6-60,1));g.wait_for_timeout(3500);T('touchStart',(L*.17,S*.6-60,1),(L*.83,S*.6,2));T('touchMove',(L*.17,S*.6-60,1),(L*.83+55,S*.6,2));g.wait_for_timeout(2500);shot('sticks');T('touchEnd');c=pos();print(name,'walked and looked',a,'>',c);assert max(abs(c[0]-a[0]),abs(c[1]-a[1]))>.3 and c[3]<a[3]-.1
        g.wait_for_timeout(1200);d=pos();g.wait_for_timeout(1200);assert abs(pos()[3]-d[3])<.02;g.touchscreen.tap(*B('#spot'));g.wait_for_timeout(1000);e=pos();print('  back at the spot',e);assert abs(e[0]-a[0])<.3 and abs(e[1]-a[1])<.3
        # the phone is turned while inside, and again in the gallery
        g.evaluate('document.fullscreenElement&&document.exitFullscreen()');g.wait_for_timeout(600);g.set_viewport_size({'width':h,'height':w});g.wait_for_timeout(1500);shot('turned');g.touchscreen.tap(*B('#out'));g.wait_for_function("__pw.mode==='menu'");g.wait_for_timeout(900);shot('back');print('  turned, back in the gallery');g.context.close()
    b.close()
finally:
    if srv: srv.kill()
print('errors:',err or 'none')
