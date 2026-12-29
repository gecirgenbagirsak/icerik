// 3. bölüm: Kendi e-ticaret sitesi. Yardımcılar (T, M, G, P...) sahne.html içinde.
function pencere(w,h){RR(-w/2,-h/2,w,h,22,LIGHT);c.save();c.beginPath();c.roundRect(-w/2,-h/2,w,h,22);c.clip();c.fillStyle='#DCCFE8';c.fillRect(-w/2,-h/2,w,58);c.restore();[CORAL,MUTE,PINK].forEach((k,i)=>{c.beginPath();c.arc(-w/2+34+i*32,-h/2+29,10,0,7);c.fillStyle=k;c.fill()});RR(-w/2+134,-h/2+15,w-160,28,14,WHITE)}
function kisi(x,y,s,col){G(()=>{c.fillStyle=col;c.beginPath();c.arc(0,-13,11,0,7);c.fill();c.beginPath();c.arc(0,22,20,Math.PI,0);c.fill()},{x,y,s})}
var BOLUM={ad:'Kendi siten',bolum:'3. bölüm: Kendi sitesi',kanca:'Bu siteden cebine',etiket:[2.2,3.3],birim:'1 satıştan',
nesne(){G(()=>{pencere(400,560);G(()=>dress(),{y:-22,s:.64});RR(-130,206,260,54,27,MAG);T('Satın al',0,242,28,{w:700,al:'center'})},{y:10})},
hesap(r){const reklam=r.tiklama_ucreti*r.kac_tikta_satis;return{reklam,iade:2*r.kargo/(r.kac_paketten_biri_iade-1)}},
kesintiler(){return[{ad:'Reklam',v:K.reklam,at:23},{ad:'Sanal POS',v:R.sanal_pos,at:28.4},{ad:'Kargo',v:R.kargo,at:31.4},{ad:'İade kargosu',v:K.iade,at:38},{ad:'Site paketi, poşet',v:R.site_paketi_poset,at:41},{ad:'Bağkur, vergi',v:R.bagkur_muhasebe_kdv_vergi,at:47.4}]},
cubuk:{get baslik(){return`${n(R.aylik_adet)} satışın sonunda`},iki:()=>[[K.reklam*R.aylik_adet,MUTE,'Reklama giden',`${n(K.reklam)} TL × ${n(R.aylik_adet)} satış`],[K.kalan*R.aylik_adet,CORAL,'Site sahibine kalan',`${n(K.kalan)} TL × ${n(R.aylik_adet)} satış`]]},
siradaki:['Kafe','Market','Lokanta','Kuaför','Telefon aksesuarı','Oto yıkama'],
S:{reklam(t){dark();const go=io(P(t,21.4,.55)),N=R.kac_tikta_satis;
 if(go<1)G(()=>{const once=1-P(t,12.3,.35);
  if(once>0)G(()=>{T('Site açıldı,',90,330,60,{w:700,a:P(t,10,.3)});T('gelen giden yok',90,408,60,{w:800,col:CORAL,a:P(t,10.4,.3)});
   G(()=>{pencere(760,560);T('0',0,70,230,{w:800,col:INDIGO,al:'center'});T('ziyaretçi',0,150,48,{w:600,col:MUTEL,al:'center'})},{x:W/2,y:850,s:ob(P(t,10.1,.45))})},{a:once});
  const v=P(t,12.6,.35);if(v>0)G(()=>{T('Reklam verdi,',90,330,60,{w:700});T(`${N} kişi tıkladı`,90,408,60,{w:800,col:PINK});
   const al=P(t,16.4,.4);for(let i=0;i<N;i++){const p=ob(P(t,12.8+i*.035,.3)),x=135+(i%10)*90,y=520+Math.floor(i/10)*84,sec=i==27;if(p>0){if(sec&&al>0){c.save();c.globalAlpha*=al;c.beginPath();c.arc(x,y+2,44,0,7);c.fillStyle=WHITE;c.fill();c.restore()}G(()=>kisi(x,y,1.05*p,sec&&al>.5?MAG:MUTE),{a:sec?1:1-.62*al})}}
   T('1 kişi aldı',90,1000,52,{w:800,a:al});T(`${N} tık × ${n(R.tiklama_ucreti)} TL`,990,1000,44,{w:600,al:'right',col:MUTE,a:P(t,14.6,.35)});
   const d=ob(P(t,18.8,.45));if(d>0)G(()=>{RR(-450,-100,900,200,24,CORAL);T('1 satışın reklamı',-405,16,44,{w:700,col:INDIGO});M(K.reklam,410,36,110,{al:'right',col:INDIGO})},{x:W/2,y:1190,s:d})},{a:v})
 },{y:-go*140,a:1-go});
 if(go>0)G(()=>kes(t),{y:(1-go)*160,a:go})},
// Bu bölümde kalan paralar değil hesap yapısı karşılaştırılır: soldaki rakam reklam sonrası, sağdaki reklam öncesi olurdu.
yapi(t){dark();const a=io(P(t,78,.6));c.fillStyle=LIGHT;c.fillRect(L(0,W/2,a),0,W,H);
 T('Kendi siten',270,330,50,{w:700,al:'center',a});T('Mağazanolsun',810,330,50,{w:700,al:'center',col:INDIGO,a,max:440});
 const sat=(y,at,bas,sol,sag)=>{const p=ob(P(t,at,.45)),q=P(t,at,.25);[[270,sol,CORAL,MUTE],[810,sag,MAG,MUTEL]].forEach(([x,f,col,alt])=>{T(bas,x,y,34,{w:600,al:'center',col:alt,a:q,max:450});G(()=>f(col),{x,y:y+150,s:p})})};
 sat(450,78.8,'Reklam ve paket dışı kesinti',k=>T(String(B.kesintiler().length-2),0,0,150,{w:800,al:'center',col:k}),k=>T('1',0,0,150,{w:800,al:'center',col:k}));
 sat(745,80.6,'Ürüne önceden ödenen',k=>M(R.alis,0,0,130,{al:'center',col:k}),k=>M(0,0,0,130,{al:'center',col:k}));
 ln([[80,672],[460,672]],'rgba(255,255,255,.3)',3);ln([[620,672],[1000,672]],'#CDBCE0',3);
 const b=oc(P(t,82,.45));if(b>0)G(()=>{RR(70,1010,940,300,24,INK2,WHITE,3);T('Reklam verirsen burada da düşersin.',W/2,1085,40,{w:700,al:'center',max:880});T(`Kazancın ${n(K.net)} TL, reklam sınırın da o.`,W/2,1160,40,{w:700,al:'center',col:CORAL,max:880});T('Mağaza paketi ve yıllık bedel baştan belli.',W/2,1245,38,{w:500,al:'center',max:880,a:P(t,84,.3)})},{a:b,y:(1-b)*50});
 T('Örnek hesap',270,1385,28,{w:500,col:MUTE,al:'center',a});T(`${n(R.satis)} TL’lik 1 satış`,810,1385,28,{w:500,col:MUTEL,al:'center',a})}},
sahne:[['01-kanca',0,7,'kanca'],['02-seri-karti',7,10,'kart'],['03-reklam',10,27,'reklam'],['04-pos-kargo',27,37,'serit'],['05-iade-site',37,45,'serit'],['06-vergi',45,52,'serit'],['07-cebine-kalan',52,64,'sonuc'],['08-magazanolsun',64,78,'magaza'],['09-yan-yana',78,86,'yapi'],['10-kapanis',86,92,'kapanis']],
altyazi(){const bin=v=>v%1000?n(v):`${v/1000} bin`;return[
[0,2.1,'Aynı elbiseyi bu kez kendi sitesinde satıyor.'],[2.1,3.2,`${n(R.alis)} liraya aldı,`],[3.2,4.2,`${n(R.satis)} liraya sattı.`],[4.2,5.6,`Pazaryeri komisyonu yok. ${n(K.sandi)} lira kazandı, değil mi?`],[5.6,7,'Kazandım sandı.'],
[7,10,'Gelin, sitenin arkasına bakalım.'],[10,12.5,'Site açıldı ama müşteri kendiliğinden gelmiyor.'],[12.5,14.4,`Reklam verdi, ${R.kac_tikta_satis} kişi tıkladı.`],[14.4,16.2,`Her tıklama ${n(R.tiklama_ucreti)} lira.`],[16.2,18.4,'Alan sadece 1 kişi.'],[18.4,23.8,`Yani tek satışın reklamı ${n(K.reklam)} lira.`],[23.8,27,`Kaldı ${n(K.kaldi[0])}.`],
[27,30.2,`Sanal POS komisyonu ${n(R.sanal_pos)} lira,`],[30.2,33.2,`kargo ${n(R.kargo)} lira.`],[33.2,37,`Kaldı ${n(K.kaldi[2])}.`],
[37,40.2,`Diyelim ${R.kac_paketten_biri_iade} paketten biri iade: satış başına ${n(K.iade)} lira.`],[40.2,42.8,`Site paketi ve poşet ${n(R.site_paketi_poset)} lira.`],[42.8,45,`Kaldı ${n(K.kaldi[4])}.`],[45,50.5,`Bağkur, muhasebe, KDV, gelir vergisi: ${n(R.bagkur_muhasebe_kdv_vergi)} lira.`],
[52.2,53.6,`${n(K.sandi)} kazandım sandı,`],[53.6,56.4,`cebine ${n(K.kalan)} lira kaldı.`],[56.4,58.6,`${n(R.aylik_adet)} satışta reklama ${bin(K.reklam*R.aylik_adet)} lira gitti,`],[58.6,62,`kendisine ${bin(K.kalan*R.aylik_adet)} lira kaldı.`],
[64,67.8,`Şimdi Mağazanolsun’da ${n(R.satis)} liralık bir satış.`],[67.8,70.8,`Kazanç oranın yüzde ${R.kazanc_orani}: ${n(K.prim)} lira.`],[70.8,73.2,`Vergi kesintisi ${n(K.stopaj)} lira.`],[73.2,76,`Hesabına geçen ${n(K.net)} lira.`],[76,78,'Hesap bu kadar.'],
[78.6,80.4,`Reklamı ve paketi saymasan bile orada ${B.kesintiler().length-2} kesinti var, burada 1.`],[80.4,81.9,'Ürüne önceden para bağlamak yok.'],[81.9,83.8,`Reklam verirsen burada da düşersin, sınırın belli: ${n(K.net)} lira.`],[83.8,86,'Mağaza paketi ve yıllık bedel de baştan belli.'],
[86,87.6,'Birinde hesabı sonradan çözersin,'],[87.6,89.2,'diğerinde satmadan önce bilirsin.'],[89.2,92,'Sırada hangi iş olsun? Yorumlara yaz.']]}
};
