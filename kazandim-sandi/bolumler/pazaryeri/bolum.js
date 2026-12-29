// 2. bölüm: Pazaryeri. Yardımcılar (T, M, G, P...) sahne.html içinde.
const KRAFT='#E3B98A',KRAFT2='#C99A66';
function koli(col=KRAFT,bant=MAG){RR(-170,-110,340,270,10,col);c.fillStyle=KRAFT2;c.globalAlpha*=.55;c.fillRect(-170,-110,340,16);c.globalAlpha/=.55;c.fillStyle=bant;c.fillRect(-28,-110,56,270);RR(58,60,92,74,6,WHITE);for(let i=0;i<3;i++)ln([[72,80+i*17],[i==2?112:136,80+i*17]],INDIGO,5)}
var BOLUM={ad:'Pazaryeri',bolum:'2. bölüm: Pazaryeri',kanca:'Bu paketten cebine',etiket:[2.2,3.3],birim:'1 satıştan',
nesne(){G(()=>{hanger(WHITE);dress()},{y:-70,s:.86});ln([[-170,60],[-236,8]],KRAFT2,26);ln([[170,60],[236,8]],KRAFT2,26);G(()=>koli(),{y:165})},
hesap(r){const teslim=r.kac_paketten_biri_iade-1;return{teslim,komisyon:r.satis*r.komisyon_orani/100,iade:r.iade_basina_kargo/teslim}},
kesintiler(){return[{ad:'Pazaryeri komisyonu',v:K.komisyon,at:12},{ad:'Kargo, hizmet bedeli',v:R.kargo_hizmet_bedeli,at:16.4},{ad:'İade kargosu',v:K.iade,at:33},{ad:'Reklam, poşet',v:R.reklam+R.paketleme,at:40.2},{ad:'Bağkur, vergi',v:R.bagkur_muhasebe_vergi,at:47.4}]},
cubuk:{get baslik(){return`${n(R.aylik_adet)} satışın sonunda`},iki:()=>[[K.komisyon*R.aylik_adet,MUTE,'Pazaryeri','yalnızca komisyon'],[K.kalan*R.aylik_adet,CORAL,'Satıcı',`${n(K.kalan)} TL × ${n(R.aylik_adet)} satış`]]},
varyok:['Paketleme','Kargo gideri','Stok'],not:()=>[`Aynı ${n(R.reklam)} TL reklamla ${n(K.net-R.reklam)} TL kalır.`,'Mağaza paketi ve yıllık bedel baştan belli.'],
siradaki:['Kafe','Market','Lokanta','Kuaför','Telefon aksesuarı','Kendi e-ticaret sitesi'],
S:{iade(t){dark();const go=io(P(t,31.4,.55));
 if(go<1)G(()=>{const N=R.kac_paketten_biri_iade,x0=i=>W/2+(i-(N-1)/2)*225;
  T(`${N} paket gönderdi,`,90,330,60,{w:700,a:P(t,20,.3)});T('biri geri döndü',90,408,60,{w:800,col:CORAL,a:P(t,22,.3)});
  ln([[60,745],[1020,745]],MUTE,10);
  for(let i=0;i<N;i++){const son=i==N-1,a=oc(P(t,20.1+i*.22,.5)),g=son?P(t,22.1,.35):0,s=.58;
   G(()=>{koli();if(g>0){c.globalAlpha*=g;koli(CORAL,'#C4532B')}},{x:x0(i)-(1-a)*700+(son?-Math.sin(g*Math.PI)*26:0),y:645,s,a});
   const d=P(t,son?22.5:21.3+i*.15,.3);if(d>0)G(()=>{if(son){ln([[34,0],[-30,0]],CORAL,11);ln([[-8,-24],[-32,0],[-8,24]],CORAL,11)}else ln([[-26,0],[-6,20],[30,-22]],WHITE,11)},{x:x0(i),y:520,s:ob(d)})}
  const a=oc(P(t,23.7,.4));if(a>0)G(()=>{T('Gidiş + dönüş kargosu',90,0,44,{w:600});M(R.iade_basina_kargo*a,990,8,84,{al:'right',col:CORAL})},{y:905,x:(1-a)*-60,a});
  const b=oc(P(t,26.4,.4));if(b>0)G(()=>T(`÷ ${K.teslim} teslim edilen satış`,990,0,44,{w:600,al:'right',col:MUTE}),{y:1010,x:(1-b)*60,a:b});
  const d=ob(P(t,27.6,.45));if(d>0)G(()=>{RR(-450,-100,900,200,24,CORAL);T('Her satışa',-405,16,46,{w:700,col:INDIGO});M(K.iade,410,36,110,{al:'right',col:INDIGO})},{x:W/2,y:1190,s:d})
 },{y:-go*140,a:1-go});
 if(go>0)G(()=>kes(t),{y:(1-go)*160,a:go})}},
sahne:[['01-kanca',0,7,'kanca'],['02-seri-karti',7,10,'kart'],['03-komisyon-kargo',10,20,'serit'],['04-iade',20,37,'iade'],['05-reklam',37,45,'serit'],['06-vergi',45,52,'serit'],['07-cebine-kalan',52,64,'sonuc'],['08-magazanolsun',64,78,'magaza'],['09-yan-yana',78,86,'yanyana'],['10-kapanis',86,92,'kapanis']],
altyazi(){const bin=v=>v%1000?n(v):`${v/1000} bin`,o=String(R.komisyon_orani).replace('.',',');return[
[0,2.1,'Aynı elbiseyi bu kez pazaryerinde satıyor.'],[2.1,3.2,`${n(R.alis)} liraya aldı,`],[3.2,4.2,`${n(R.satis)} liraya sattı.`],[4.2,5.6,`Dükkân kirası da yok. ${n(K.sandi)} lira kazandı, değil mi?`],[5.6,7,'Kazandım sandı.'],
[7,10,'Gelin, bu paketin içini açalım.'],[10,14.2,`Pazaryeri komisyonu yüzde ${o}: ${n(K.komisyon)} lira.`],[14.2,15.8,`Kaldı ${n(K.kaldi[0])}.`],[15.8,18.2,`Kargo ve hizmet bedeli ${n(R.kargo_hizmet_bedeli)} lira.`],[18.2,20,`Kaldı ${n(K.kaldi[1])}.`],
[20,23.5,`Diyelim ${R.kac_paketten_biri_iade} paketten biri iade oldu.`],[23.5,27.2,'Gidiş kargosu da dönüş kargosu da onun cebinden.'],[27.2,33.8,`Kalan her satışa ${n(K.iade)} lira biniyor.`],[33.8,37,`Kaldı ${n(K.kaldi[2])}.`],
[37,39.6,'Öne çıkmak için reklam,'],[39.6,42.2,`üstüne poşet, etiket: ${n(R.reklam+R.paketleme)} lira.`],[42.2,45,`Kaldı ${n(K.kaldi[3])}.`],[45,50.5,`Bağkur, muhasebe, gelir vergisi: ${n(R.bagkur_muhasebe_vergi)} lira.`],
[52.2,53.6,`${n(K.sandi)} kazandım sandı,`],[53.6,56.4,`cebine ${n(K.kalan)} lira kaldı.`],[56.4,58.6,`${n(R.aylik_adet)} satışta pazaryeri ${bin(K.komisyon*R.aylik_adet)} lira komisyon aldı,`],[58.6,62,`satıcıya ${bin(K.kalan*R.aylik_adet)} lira kaldı.`],
[64,67.8,`Şimdi Mağazanolsun’da ${n(R.satis)} liralık bir satış.`],[67.8,70.8,`Kazanç oranın yüzde ${R.kazanc_orani}: ${n(K.prim)} lira.`],[70.8,73.2,`Vergi kesintisi ${n(K.stopaj)} lira.`],[73.2,76,`Hesabına geçen ${n(K.net)} lira.`],[76,78,'Hesap bu kadar.'],
[78.9,81.9,'Paketleme yok, kargo gideri yok, stok yok.'],[81.9,83.8,`Aynı ${n(R.reklam)} liralık reklamla ${n(K.net-R.reklam)} lira kalır.`],[83.8,86,'Mağaza paketi ve yıllık bedel de baştan belli.'],
[86,87.6,'Birinde kesintileri sonradan görürsün,'],[87.6,89.2,'diğerinde kazancını satmadan önce bilirsin.'],[89.2,92,'Sırada hangi iş olsun? Yorumlara yaz.']]}
};
