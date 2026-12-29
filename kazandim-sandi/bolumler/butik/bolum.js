// 1. bölüm: Butik. Yardımcılar (T, M, G, P...) sahne.html içinde.
var BOLUM={ad:'Butik',bolum:'1. bölüm: Butik',kanca:'Bu elbiseden cebine',etiket:[.5,2.2],birim:'1 elbiseden',
nesne(){hanger(WHITE);dress()},
hesap(r){const sabit=r.kira+r.eleman_maliyeti+r.diger_giderler;return{sabit,sabitPay:sabit/r.aylik_adet}},
kesintiler(){return[{ad:'KDV farkı',v:R.kdv_farki,at:12.6},{ad:'Kart komisyonu',v:R.kart_komisyonu,at:15.6},{ad:'Kira, eleman, fatura',v:K.sabitPay,at:34.2},{ad:'Stok, indirim',v:R.stok_indirim_payi,at:42.6},{ad:'Vergi, Bağkur',v:R.vergi_bagkur_payi,at:47.6}]},
cubuk:{baslik:'Bir ayın sonunda',iki:()=>[[K.kalan*R.aylik_adet,CORAL,'Dükkân sahibi',`${n(K.kalan)} TL × ${n(R.aylik_adet)} parça`],[R.eleman_net_maas,MUTE,'Yanındaki eleman','2027 net asgari ücret']]},
varyok:['Kira','Eleman','Elde kalan beden'],not:()=>['Reklam verirsen ayrıca düşersin.','Paket ve yıllık bedel baştan belli.'],
siradaki:['Kafe','Market','Lokanta','Pazaryeri','Telefon aksesuarı','Kendi e-ticaret sitesi'],
S:{sabit(t){dark();
 const go=io(P(t,31.9,.55)); // döküm çıkar, şerit girer
 if(go<1)G(()=>{
  T('Dükkânın aylık gideri',90,330,54,{w:700,a:P(t,20,.35)});
  const rows=[['kira','Kira',R.kira,20.7],['eleman','1 eleman',R.eleman_maliyeti,22.8],['diger','Fatura ve diğer',R.diger_giderler,25]];
  rows.forEach(([i,ad,v,at],k)=>{const a=oc(P(t,at,.45)),y=460+k*160;if(a<=0)return;G(()=>{c.beginPath();c.arc(56,0,56,0,7);c.fillStyle=MAG;c.fill();G(icon[i],{x:56,s:.62});T(ad,140,14,38,{w:600,max:370});M(v*oc(P(t,at,.7)),900,20,64,{al:'right'})},{x:90-(1-a)*80,y,a})});
  const a=P(t,27.2,.35);if(a>0){ln([[90,880],[90+900*oc(a),880]],'rgba(255,255,255,.5)',4);T('Ayda',90,975,40,{w:600,col:MUTE,a});M(K.sabit*oc(P(t,27.2,.7)),990,985,96,{al:'right',col:CORAL,a})}
  const b=oc(P(t,28.9,.4));if(b>0)G(()=>{T(`÷ ${n(R.aylik_adet)} parça satış`,990,0,48,{w:600,al:'right',col:MUTE})},{y:1090,x:(1-b)*60,a:b});
  const d=ob(P(t,30,.45));if(d>0)G(()=>{RR(-450,-100,900,200,24,CORAL);T('Her elbiseye',-405,16,46,{w:700,col:INDIGO});M(K.sabitPay,410,36,110,{al:'right',col:INDIGO})},{x:W/2,y:1255,s:d})
 },{y:-go*140,a:1-go});
 if(go>0)G(()=>kes(t),{y:(1-go)*160,a:go})},
stok(t){dark();const go=io(P(t,41.5,.55));
 if(go<1)G(()=>{T('Sezon bitti,',90,330,60,{w:700,a:P(t,38,.3)});T('bunlar askıda kaldı',90,408,60,{w:800,col:PINK,a:P(t,38.2,.3)});
  ln([[60,560],[1020,560]],MUTE,12);
  for(let k=0;k<5;k++){const a=ob(P(t,38.2+k*.13,.4)),x=165+k*188;const old=k>1,g=P(t,39.5+k*.1,.3);
   G(()=>{G(()=>hanger(MUTE),{});dress();if(old){c.globalAlpha*=g;dress('#7B6A9C')}},{x,y:560+327*.62,s:.62*a,r:Math.sin(t*2.2+k)*.02});
   if(old){const s=ob(P(t,39.7+k*.12,.35));G(()=>{c.beginPath();c.arc(0,0,66,0,7);c.fillStyle=CORAL;c.fill();T('%50',0,17,44,{w:800,col:INDIGO,al:'center'})},{x,y:845,s,r:-.12})}}
  const b=P(t,40.2,.4);T('Kârdan verilen pay',90,1130,42,{w:600,col:MUTE,a:b});M(R.stok_indirim_payi,86,1265,130,{pre:'−',col:CORAL,a:b})},{y:-go*140,a:1-go});
 if(go>0)G(()=>kes(t),{y:(1-go)*160,a:go})}},
sahne:[['01-kanca',0,7,'kanca'],['02-seri-karti',7,10,'kart'],['03-kdv-kart',10,20,'serit'],['04-sabit-gider',20,38,'sabit'],['05-kalan-stok',38,46,'stok'],['06-vergi',46,52,'serit'],['07-cebine-kalan',52,64,'sonuc'],['08-magazanolsun',64,78,'magaza'],['09-yan-yana',78,86,'yanyana'],['10-kapanis',86,92,'kapanis']],
altyazi(){const bin=v=>v%1000?n(v):`${v/1000} bin`;return[
[0,2.1,`Butikçi bu elbiseyi ${n(R.alis)} liraya aldı,`],[2.1,3.9,`${n(R.satis)} liraya sattı.`],[3.9,5.6,`${n(K.sandi)} lira kazandı, değil mi?`],[5.6,7,'Kazandım sandı.'],
[7,10,'Gelin, cebine ne kaldığına bakalım.'],[10,12.3,'Önce devlet ve banka.'],[12.3,15.2,`KDV farkı ${n(R.kdv_farki)} lira,`],[15.2,17.6,`kart komisyonu ${n(R.kart_komisyonu)} lira.`],[17.6,20,`Kaldı ${n(K.kaldi[1])}.`],
[20,22.5,`Dükkânın kirası ${bin(R.kira)}.`],[22.5,24.8,`Bir elemanın maliyeti ${bin(R.eleman_maliyeti)}.`],[24.8,27.8,`Elektrik, muhasebe, poşet ${bin(R.diger_giderler)}.`],[27.8,30,`Ayda ${n(R.aylik_adet)} parça satsa,`],[30,34,`her elbiseye ${n(K.sabitPay)} lira gider biniyor.`],[34.8,38,`Kaldı ${n(K.kaldi[2])}.`],
[38,41.5,'Satılmayan bedenler, sezon sonu indirimi:'],[41.5,43.6,`${n(R.stok_indirim_payi)} lira daha.`],[43.6,46,`Kaldı ${n(K.kaldi[3])}.`],[46,50.5,`Bağkur ve gelir vergisi: ${n(R.vergi_bagkur_payi)} lira.`],
[52.2,53.6,`${n(K.sandi)} kazandım sandı,`],[53.6,56.4,`cebine ${n(K.kalan)} lira kaldı.`],[56.4,58.6,`Ayda ${bin(K.kalan*R.aylik_adet)} lira.`],[58.6,62,`Yanında çalışan elemanın maaşı ${n(R.eleman_net_maas)}.`],
[64,67.8,`Şimdi Mağazanolsun’da ${n(R.satis)} liralık bir satış.`],[67.8,70.8,`Kazanç oranın yüzde ${R.kazanc_orani}: ${n(K.prim)} lira.`],[70.8,73.2,`Vergi kesintisi ${n(K.stopaj)} lira.`],[73.2,76,`Hesabına geçen ${n(K.net)} lira.`],[76,78,'Hesap bu kadar.'],
[78.9,81.9,'Kira yok, eleman yok, elde kalan beden yok.'],[81.9,83.8,'Reklam verirsen onu düşersin,'],[83.8,86,'paket ve yıllık bedel de baştan belli.'],
[86,87.6,'Birinde ne kaldığını ay sonunda öğrenirsin,'],[87.6,89.2,'diğerinde satmadan önce bilirsin.'],[89.2,92,'Sırada hangi iş olsun? Yorumlara yaz.']]}
};
