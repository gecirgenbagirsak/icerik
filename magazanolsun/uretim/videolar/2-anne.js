// Çalışmak istiyorsun ama çocuğu bırakacak kimsen yok mu?
function SAHNE(){
 CLIP=[['4656058',0,50],['6955731',s(2)-.08,50],['5581816',s(3)-.06,50],['10732200',s(4)-.08,95],['10843018',s(5)-.06,40],['5084839',s(6)-.04,50],['1737663',s(7)-.1,50],['2933410',s(8)-.12,50]];FLAS=[3,7];
 PAN=[
 [W(0,'ama')-.25,s(1)-.15,t=>{const a=W(0,'ama');return at(70,200,'Çocuğa kim bakacak?',{cls:'h',o:E(t,a)})+[['Annem','uzakta oturuyor'],['Kreş','bütçeyi aşıyor'],['Eşim','o da işte']].map((q,i)=>satir(t,a+.3+i*.42,300+i*134,I.no(66),q[0],q[1])).join('')}],
 [W(1,'videonun')-.35,s(2)-.02,t=>{const a=W(1,'videonun')-.3;return kilitli(t,a,'Mesaisiz bir yol')+cizgi(t,a,a+.3,W(1,'sonunda')-.1)}],
 [s(2)-.02,s(3)-.02,t=>{const a=s(2),U=[[W(2,'sabah'),6,'#8f92c9','Kahvaltı'],[W(2,'öğlen'),7,'#6f73b8','Okul, ev'],[W(2,'akşam'),6,'#565a9c','Yemek, ödev'],[W(2,'çocuk'),1,'#fab33f','Sana kalan']];let h='',top=0;const R=170,C=2*Math.PI*R,T=20;
  let sv=`<svg width=420 height=420 viewBox="0 0 420 420"><circle cx=210 cy=210 r=${R} fill=none stroke="#23245a" stroke-width=52 />`;
  U.forEach((q,i)=>{const p=E(t,q[0]-.05,.5),b=q[1]/T;sv+=`<circle cx=210 cy=210 r=${R} fill=none stroke="${q[2]}" stroke-width=${i==3?66:52} stroke-dasharray="${Math.max(0,(b-.008)*C*p)} ${C}" transform="rotate(${top*360-90} 210 210)"/>`;top+=b;h+=pop(t,q[0]-.05,540,205+i*122,`<div style="display:flex;align-items:center;gap:24px;white-space:nowrap"><div style="width:44px;height:44px;border-radius:12px;background:${q[2]}"></div><span style="font-weight:${i==3?900:600};font-size:${i==3?52:46}px;color:${i==3?'#fab33f':'#fff'}">${q[3]}</span></div>`)});
  sv+='</svg>';const son=t>U[3][0];h+=at(70,220,sv,{o:E(t,a)})+at(150,son?335:375,son?`<div style="font-weight:900;font-size:120px;line-height:1;color:#fab33f">1</div><div style="font-size:40px;font-weight:600">saat</div>`:'<div style="font-size:46px;font-weight:600">bir günün</div>',{o:E(t,a+.1),st:'width:260px;text-align:center'});return h}],
 [s(3)-.02,s(4)-.2,t=>{const a=s(3)+.05;return at(70,195,'İş ilanları',{cls:'h',o:E(t,a)})+[['Tam zamanlı','09.00 – 18.00'],['Vardiyalı','gece dahil'],['Hafta sonu','cumartesi, pazar']].map((q,i)=>satir(t,a+.25+i*.55,290+i*132,I.no(66),q[0],q[1])).join('')}],
 [W(4,'telefonunu')-.3,W(5,'çünkü')-.12,t=>{const a=W(4,'bir'),b=W(4,'sipariş')-.1;if(t<b)return pop(t,a-.1,360,205,`<div style="width:650px;background:#e21e63;border-radius:34px 34px 8px 34px;padding:26px"><div style="background:#fff;border-radius:22px;height:300px;display:flex;align-items:center;justify-content:center;gap:40px;color:#12122f">${I.box()}<div style="font-weight:600;font-size:42px;line-height:1.25">Bunu<br>gördün mü?</div></div><div style="font-size:36px;margin-top:18px;font-weight:600">magazan.com/urun</div></div>`)+pop(t,W(4,'tanıttın')+.1,70,440,I.plane.replace(/150/g,'150'))+at(740,640,'gönderildi',{o:E(t,W(4,'tanıttın')+.3),st:'font-size:34px;color:#b9bbe6;width:270px;text-align:right'});
   return bildirim(t,b)+(t>s(5)-.05?pop(t,s(5)-.05,70,440,`<div class=k style="width:940px;height:200px;display:flex;align-items:center;justify-content:center;gap:50px">${I.truck(170)}<span style="font-weight:600;font-size:50px">Kargo kuyruğu yok</span>${I.ok(76)}</div>`):'')}],
 [W(5,'çünkü')-.12,s(6)-.16,t=>bildirim(t,0)+akis(t,W(5,'ürün')-.1,W(5,'tedarikçide')-.15,W(5,'tedarikçide')+.4,W(5,'tedarikçide')+.35)],
 [W(6,'mağazanolsun')-.3,s(7)-.14,t=>liste(t,W(6,'mağazanolsun')-.15,[[W(6,'kurulur')-.2,'Mağazan kurulur'],[W(6,'kargo')-.05,'Kargo ve iade sistemde'],[W(6,'boş')-.05,'Sen boş vaktinde tanıtırsın']])],
 [s(7)-.14,s(8)-.2,t=>acik(t,s(7),[[s(7),'Ücretsiz değil'],[W(7,'hemen')-.05,'Hemen kazandırmaz'],[W(7,'düzenli')-.05,'Düzenli emek ister',1]])],
 ctaPan()];
 BIG=[[0,0,2,[0]],[1,0,4,[0]],[4,0,3,[1,2]],[4,3,2,[]],[6,0,4,[2,3]],[8,0,3,[2]],[8,3,4,[6]]];
 SES=[[W(4,'sipariş')-.1,'zil'],[W(6,'kurulur')-.2,'zil']];
}
