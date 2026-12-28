// node kare.js <iş klasörü> <videolar/x.js> <baş kare> <son kare> [test: virgüllü saniyeler]
// node kare.js <iş klasörü> <videolar/x.js> bilgi  -> olay.json (süre ve efekt anları; ses.py okur)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{let [D,V,A,Bk,T]=process.argv.slice(2);D=path.resolve(D);const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>{console.error(e.message);process.exit(1)});
await p.goto('file://'+path.join(__dirname,'sahne.html'));
const svg=f=>'data:image/svg+xml;base64,'+fs.readFileSync(path.join(__dirname,f)).toString('base64');
await p.addScriptTag({path:V});
await p.evaluate(async([z,l])=>{await Promise.all([400,600,900].map(w=>document.fonts.load(w+' 40px P','ığşİ')));kur(z,l)},[JSON.parse(fs.readFileSync(D+'/zaman.json')),svg('logo.svg')]);
const info=await p.evaluate(()=>({END,CLIP,PAN:PAN.map(x=>x[0]),POP:[...POP],SES}));if(A==='bilgi'){fs.writeFileSync(D+'/olay.json',JSON.stringify(info));console.log(info.END,'sn',Math.ceil(info.END*30),'kare',JSON.stringify(info.CLIP));return b.close()}
const ks=T?T.split(',').map(x=>Math.round(x*30)):Array.from({length:Bk-A},(_,i)=>+A+i);
fs.mkdirSync(D+(T?'/test':'/kare'),{recursive:true});
for(const k of ks){const n=await p.evaluate(k=>ciz(k/30),k);const dir=D+'/f/'+info.CLIP[n[0]][0];const say=(kare[dir]??=fs.readdirSync(dir).length);const i=Math.min(say,Math.max(1,Math.round((n[1]+(info.CLIP[n[0]][3]||0))*30)+1));
await p.evaluate(async s=>{const f=document.getElementById('f');if(f.src!==s){f.src=s;await f.decode()}},'file://'+dir+'/'+String(i).padStart(4,'0')+'.jpg');
await p.screenshot({path:D+(T?'/test/':'/kare/')+String(k).padStart(5,'0')+'.jpg',type:'jpeg',quality:94})}
await b.close()})();const kare={};
