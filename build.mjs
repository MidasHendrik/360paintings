// Makes public/ (the website: screen, phone page) and out/index.html (everything in one file, without phone)
import fs from'node:fs';import esbuild from'esbuild';import LIST from'./src/paintings.js';
const read=f=>fs.readFileSync(f,'utf8'),b64=f=>fs.readFileSync(f).toString('base64');
const bundle=(entry,format)=>esbuild.build({entryPoints:[entry],bundle:true,format,target:'es2022',minify:true,write:false,legalComments:'none',logLevel:'error'}).then(r=>r.outputFiles[0].text.replaceAll('</script','<\\/script'));
fs.mkdirSync('out',{recursive:true});const code=await bundle('src/main.js','esm'),html=read('src/index.html');
fs.writeFileSync('public/screen.js',code);
fs.writeFileSync('public/index.html',html.replace('{{font}}','/fonts/young-serif.woff2').replace('<script type="module">/*CODE*/</script>','<script type="module" src="/screen.js"></script>').replace(/<meta name="claude:search"[^>]*>\n/,'').replace('<meta name="viewport"','<meta name="description" content="Walk into paintings with your phone as controller."><meta name="viewport"'));
fs.writeFileSync('public/k.html',read('src/phone.html').replace('/*CODE*/',await bundle('src/phone.js','iife').then(c=>()=>c)));
const tr=Object.fromEntries(LIST.filter(p=>fs.existsSync(`public/strokes/${p.id}.bin`)).map(p=>[p.id,b64(`public/strokes/${p.id}.bin`)]));
const as=Object.fromEntries((fs.existsSync('public/world')?fs.readdirSync('public/world'):[]).map(f=>[f,'data:image/webp;base64,'+b64('public/world/'+f)]));
const img=Object.fromEntries(LIST.map(p=>[p.id,'data:image/jpeg;base64,'+b64(`public/paintings/${p.id}.jpg`)]));
fs.writeFileSync('out/index.html',html.replace('{{font}}','data:font/woff2;base64,'+b64('public/fonts/young-serif.woff2')).replace('<script type="module">',()=>`<script>var IMAGES=${JSON.stringify(img)},STROKES=${JSON.stringify(tr)},ASSETS=${JSON.stringify(as)}</script>\n<script type="module">`).replace('/*CODE*/',()=>code));
for(const f of['public/screen.js','public/index.html','public/k.html','out/index.html'])console.log(f,Math.round(fs.statSync(f).size/1024)+' kB');
