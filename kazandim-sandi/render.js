// node render.js [kareler t1,t2,..]   -> cikti/ altına klipler, tam video, altyazılı önizleme, kapak
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{spawn,execFileSync}=require('child_process');
const D=__dirname,O=process.env.CIKTI||path.join(D,'cikti'),FPS=30,R=JSON.parse(fs.readFileSync(D+'/rakamlar.json'));
fs.mkdirSync(O+'/klipler',{recursive:true});fs.mkdirSync(O+'/_a',{recursive:true});
(async()=>{const b=await chromium.launch();
 const ac=async cap=>{const p=await b.newPage();p.on('pageerror',e=>{throw e});await p.goto('file://'+D+'/sahne.html');const k=await p.evaluate(([r,c])=>kur(r,c),[R,cap]);return[p,k]};
 if(process.argv[2]){const[p]=await ac(true);for(const t of process.argv[2].split(','))fs.writeFileSync(`${O}/k_${t.padStart(5,'0')}.jpg`,Buffer.from(await p.evaluate(t=>kare(t),+t),'base64'));await b.close();return}
 const[p0,{K,SAHNE}]=await ac(false);console.log(K);
 await p0.evaluate(()=>kapak());fs.writeFileSync(O+'/kapak.png',Buffer.from((await p0.evaluate(()=>cv.toDataURL('image/png'))).slice(22),'base64'));
 const isler=[];for(const cap of[false,true])for(const s of SAHNE)isler.push([cap,s]);isler.sort((a,b)=>(b[1][2]-b[1][1])-(a[1][2]-a[1][1]));
 const yol=(cap,s)=>cap?`${O}/_a/${s[0]}.mp4`:`${O}/klipler/${s[0]}.mp4`;
 await Promise.all([0,1,2,3].map(async()=>{const pg={};let i;while(i=isler.shift()){const[cap,s]=i;pg[cap]??=(await ac(cap))[0];
  const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r',FPS,'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',yol(cap,s)],{stdio:['pipe','inherit','inherit']});
  for(let k=s[1]*FPS;k<s[2]*FPS;k++){const o=Buffer.from(await pg[cap].evaluate(t=>kare(t),k/FPS),'base64');if(!f.stdin.write(o))await new Promise(r=>f.stdin.once('drain',r))}
  f.stdin.end();await new Promise((r,j)=>f.on('close',c=>c?j(Error('ffmpeg '+c)):r()))}}));
 await b.close();
 for(const cap of[false,true]){const l=O+'/_a/liste.txt';fs.writeFileSync(l,SAHNE.map(s=>`file '${yol(cap,s)}'`).join('\n'));execFileSync('ffmpeg',['-v','error','-y','-f','concat','-safe','0','-i',l,'-c','copy','-movflags','+faststart',`${O}/${cap?'onizleme-altyazili':'tam-video-altyazisiz'}.mp4`])}
 fs.rmSync(O+'/_a',{recursive:true})})();
