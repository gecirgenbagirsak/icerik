"""Seslendirme + kodla üretilen müzik ve efekt: python ses.py <iş klasörü> (numpy gerekir)"""
import sys,json,subprocess,wave
import numpy as np
D=sys.argv[1];R=44100;Z=json.load(open(D+"/zaman.json"));K=Z["kelime"];SON=K[8][-1][1]+1.5;N=int(SON*R);rng=np.random.default_rng(7)
raw=subprocess.run(["ffmpeg","-v","error","-i",D+"/ses.mp3","-f","f32le","-ac","1","-ar",str(R),"-"],capture_output=True,check=True).stdout
v=np.zeros(N,np.float32);q=np.frombuffer(raw,np.float32)[:N];v[:len(q)]=q
def W(s,w): return next(a for a,b,t in K[s] if t.lower().startswith(w))
m=np.zeros(N);fx=np.zeros(N)
def ekle(buf,t,x):
    i=int(t*R)
    if i<0: x=x[-i:];i=0
    x=x[:max(0,N-i)];buf[i:i+len(x)]+=x
f=lambda n:440*2**((n-69)/12)
bpm=96;b=60/bpm
def tel(n,d,g):
    t=np.arange(int(d*R))/R;return g*np.exp(-t*4.5)*(np.sin(2*np.pi*f(n)*t)+.35*np.sin(4*np.pi*f(n)*t)+.12*np.sin(6*np.pi*f(n)*t))*np.minimum(1,t/.004)
def ped(ns,d,g):
    t=np.arange(int(d*R))/R;e=np.minimum(1,t/.5)*np.minimum(1,(d-t)/.5);return g*e*sum(np.sin(2*np.pi*f(n)*t)+.5*np.sin(2*np.pi*f(n)*1.003*t) for n in ns)
min_=[[57,60,64],[53,57,60],[50,53,57],[52,56,59]];maj=[[60,64,67],[55,59,62],[57,60,64],[53,57,60]]
donus=K[5][0][0];t=0;i=0
while t<SON:
    A=(maj if t>=donus-1 else min_)[i%4];ekle(m,t,ped(A,4*b+.4,.05));ekle(m,t,ped([A[0]-12],4*b+.2,.07))
    for j in range(8): ekle(m,t+j*b/2,tel(A[[0,1,2,1][j%4]]+12*(1+(j%4==2)),.7,.10))
    if t>=b*4:
        for j in range(4):
            x=np.arange(int(.18*R))/R
            if j%2==0: ekle(m,t+j*b,.35*np.exp(-x*26)*np.sin(2*np.pi*(46*x+3.2*(1-np.exp(-x*38)))))
            ekle(m,t+(j+.5)*b,.035*np.exp(-x*70)*rng.standard_normal(len(x)))
    t+=4*b;i+=1
def vuv(t0,g=.16):
    d=.42;x=np.arange(int(d*R))/R;n=rng.standard_normal(len(x));F=np.fft.rfft(n);fr=np.fft.rfftfreq(len(x),1/R);F*=np.exp(-((np.log(fr+1)-np.log(1400))**2)/.9);n=np.fft.irfft(F,len(x));n/=abs(n).max();ekle(fx,t0-.12,g*n*np.sin(np.pi*x/d)**2)
def pop(t0,h=620,g=.13):
    x=np.arange(int(.09*R))/R;ekle(fx,t0,g*np.exp(-x*48)*np.sin(2*np.pi*(h*x+900*x*x)))
def zil(t0,g=.17):
    for k,n in enumerate((84,88,91)):
        x=np.arange(int(.9*R))/R;ekle(fx,t0+k*.09,g*np.exp(-x*6)*np.sin(2*np.pi*f(n)*x))
def pat(t0,g=.3):
    x=np.arange(int(.3*R))/R;ekle(fx,t0,g*np.exp(-x*14)*np.sin(2*np.pi*(120*x-90*x*x)))
for x in (W(0,"ama")-.25,W(1,"üçünü")-.3,K[2][0][0],W(3,"kargo")-.4,K[4][0][0],K[5][0][0]-.05,W(5,"telefonuna")-.35,W(6,"her")-.2,K[7][0][0]-.1,K[8][0][0]-.1,W(8,"detaylar")-.25): vuv(x)
for k in range(4): pop(W(0,"ama")+.55+k*.24,560+60*k)
for k in range(3): pop(W(1,"üçünü")+k*.16)
for k in range(9): pop(K[2][0][0]+.35+k*.3,300,.10)
for w in ("kargo","fatura","iade"): pop(W(3,w),700)
pat(W(2,"satılmaz"));pat(W(4,"yarıda"));zil(W(5,"sipariş")-.1)
for w in ("kurulur","kargo","eğitimlerle"): zil(W(6,w)-.1,.06)
for w in ("ücretsiz","kazanç","senin"): pop(W(7,w))
pop(W(8,"kaydet"),800,.18);vuv(W(8,"gönder")+.3)
for k in range(5): pop(W(8,"evden")-.35+k*.1,1200,.05)
zil(W(8,"evden")+.3,.09)
zarf=np.convolve(np.abs(v),np.ones(8820)/8820,"same");zarf/=zarf.max();m*=(1-.55*np.clip(zarf*4,0,1))
fd=np.ones(N);k=int(1.2*R);fd[-k:]=np.linspace(1,0,k);m=m/abs(m).max()*.20*fd
son=v/abs(v).max()*.85+m+fx*.8;son=np.clip(son,-1,1)
w=wave.open(D+"/miks.wav","wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((son*32767).astype("<i2").tobytes());w.close()
print("ses",SON)
