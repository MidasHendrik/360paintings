"""Walk the route of tools/routes/id.json without drawing: finds in half a minute where a visitor gets stuck, falls or jumps. python3 tools/walk.py id"""
import sys,os,json,math;from playwright.sync_api import sync_playwright
n=sys.argv[1];J=json.load(open(f'tools/routes/{n}.json'))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':320,'height':200});g.on('pageerror',lambda e:print('ERR',e))
    g.goto('file://'+os.getcwd()+'/out/index.html?quality=0&fast');g.evaluate("n=>{window.__d=0;__pw.open(n).then(()=>{__pw.still();window.__d=1})}",n);g.wait_for_function('window.__d',timeout=280000);g.evaluate("()=>{__pw.W.world.render=()=>{};__pw.at(...(s=>[s.x,s.z,s.yaw,s.pitch,s.eye])(__pw.W.start))}")
    for w in J['walk']:
        if w[0]!='go': continue
        r=g.evaluate("""([x,z])=>{let last=1e9,still=0,t=0,y0=null,dy=0,top=-99;for(let i=0;i<2400;i++){const q=__pw.pos,dx=x-q[0],dz=z-q[1],D=Math.hypot(dx,dz);if(D<.45)return{ok:1,t,dy,top,at:[q[0],q[1]]};let a=Math.atan2(-dx,-dz)-q[3];a=Math.atan2(Math.sin(a),Math.cos(a));__pw.look(a,0);__pw.keys({KeyW:1});__pw.draw(1/30);t+=1/30;const y=__pw.W.ground(...__pw.pos.slice(0,2));if(y0!==null)dy=Math.max(dy,Math.abs(y-y0));y0=y;top=Math.max(top,y);still=D>last-.004?still+1:0;last=D;if(still>45)return{ok:0,t,dy,top,at:[q[0],q[1]]}}return{ok:0,t,dy,top,at:__pw.pos.slice(0,2)}}""",w[1:3])
        print('ok   ' if r['ok'] else 'STUCK',w[1:3],'%.0fs, at %.1f %.1f, highest %.1f, largest step %.2f'%(r['t'],*r['at'],r['top'],r['dy']))
    b.close()
