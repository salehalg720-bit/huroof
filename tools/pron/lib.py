import numpy as np,torch,pickle,glob,csv,random,soundfile as sf
from scipy.signal import resample_poly,lfilter
P='_ a i u Q b t T J H x d D r z s S sˤ dˤ tˤ E G f q k l m n h w j'.split();IX={p:i for i,p in enumerate(P)}
SUB={'r':'l','l':'r','s':'T','T':'s'}
K=dict(zero='sˤ i f r',one='w a H i d',two='i T n a n',three='T a l a T a',four='Q a r b a E a',five='x a m s a',six='s i t a',seven='s a b E a',eight='T a m a n i j a',nine='t i s E a',right='j a m i n',left='j a s a r',up='Q a E l a',down='Q a s f a l',forward='Q a m a m',backward='x a l f',yes='n a E a m',no='l a',start='i b d a Q',stop='t a w a q a f',enable='t a f E i l',disable='t a E tˤ i l',ok='m u w a f i q',cancel='Q i l G a Q',open='f a t H',close='Q i G l a q',previous='a s a b i q',next='a t a l i',send='Q i r s a l',receive='i s t i q b a l',move='t a H r i k',rotate='t a d w i r',record='t a s J i l',enter='Q i d x a l',digit='r a q m',direction='i t i J a h',options='x i j a r a t',undo='t a r a J u E')
K['zoom in']='t a k b i r';K['zoom out']='t a sˤ G i r'
K={k:v.split() for k,v in K.items()}
HOLD={'seven','six','three','eight','left','down','digit','options','no','cancel','receive'}
def coll(w):
    o=[]
    for p in w:
        if not o or o[-1]!=p: o.append(p)
    return o
def asc(split):
    o=[]
    for r in list(csv.reader(open(f'data/asc/{split}.csv')))[1:]:
        a,sr=sf.read('data/asc/'+r[0],dtype='int16');assert sr==16000
        o.append((a,K[r[1]],r[0].split('/')[-1][:8],r[1]))
    return o
def syn():
    o=[]
    for f in sorted(glob.glob('data/syn_*.pkl')):
        o+=[(a,coll(w),s,None) for a,w,s in pickle.load(open(f,'rb'))]
    return o
BG=[sf.read(f,dtype='float32')[0] for f in glob.glob('data/asc/background_noise/*.wav')]
BG=[b if b.ndim==1 else b[:,0] for b in BG]
# mel (identical maths in JS)
NF=512;WL=400;HP=160;NM=40
win=np.hanning(WL+1)[:-1].astype(np.float32)
def melfb():
    m=lambda f:2595*np.log10(1+f/700);im=lambda x:700*(10**(x/2595)-1)
    pts=im(np.linspace(m(80),m(7800),NM+2));fr=np.arange(NF//2+1)*16000/NF
    return np.stack([np.maximum(0,np.minimum((fr-a)/(b-a),(c-fr)/(c-b))) for a,b,c in zip(pts,pts[1:],pts[2:])]).astype(np.float32)
FB=melfb()
def feats(x):
    if len(x)<WL+HP*8: x=np.pad(x,(0,WL+HP*8-len(x)))
    n=1+(len(x)-WL)//HP
    fr=np.lib.stride_tricks.sliding_window_view(x,WL)[::HP][:n]*win
    p=np.abs(np.fft.rfft(fr,NF))**2
    L=np.log(p.astype(np.float32)@FB.T+1e-7)
    e=L.mean(1);L=L-L[e>=e.max()-4].mean(0).mean()
    return np.maximum(L,-8.)/3.
def warp(x,f): # f>1 => طبقة وترددات أعلى (صوت طفل)
    return resample_poly(x,20,max(1,int(round(20*f)))).astype(np.float32) if abs(f-1)>.02 else x
def aug(a,rg,child=None):
    x=a.astype(np.float32)/32768
    f=child or (rg.uniform(1.1,1.6) if rg.random()<.6 else rg.uniform(.88,1.12));x=warp(x,f)
    x=np.pad(x,(rg.randint(800,6000),rg.randint(800,6000)))
    if rg.random()<.3: # صدى غرفة
        n=rg.randint(800,4000);h=np.random.randn(n)*np.exp(-np.arange(n)*rg.uniform(5,9)/n)*rg.uniform(.02,.08);h[0]=1
        x=np.fft.irfft(np.fft.rfft(x,2*len(x))*np.fft.rfft(h,2*len(x)))[:len(x)].astype(np.float32)
    if rg.random()<.5: # اختلاف المايك
        x=lfilter([1,rg.uniform(-.5,.5)],[1],x).astype(np.float32)
    if rg.random()<.35:
        X=np.fft.rfft(x);fr=np.fft.rfftfreq(len(x),1/16000);fc=rg.uniform(3800,7600);X*=1/(1+(fr/fc)**rg.choice([8,16,32]));X*=1/(1+(rg.uniform(40,300)/(fr+1))**4);x=np.fft.irfft(X,len(x)).astype(np.float32)
    if rg.random()<.25: m=np.abs(x).max()+1e-6;g=rg.uniform(1.5,5);x=np.tanh(x/m*g).astype(np.float32)
    if rg.random()<.4:
        n=len(x)//1600+2;x=x*np.interp(np.arange(len(x)),np.arange(n)*1600,10**(np.random.uniform(-6,6,n)/20)).astype(np.float32)
    pw=np.sqrt((x**2).mean())+1e-6;r=rg.random()
    if r<.45:
        b=rg.choice(BG);s=rg.randint(0,max(0,len(b)-len(x)-1));b=np.resize(b[s:s+len(x)],len(x));x=x+b/(np.sqrt((b**2).mean())+1e-6)*pw*10**(-rg.uniform(5,30)/20)
    elif r<.8: x=x+np.random.randn(len(x)).astype(np.float32)*pw*10**(-rg.uniform(10,40)/20)
    F=feats(x/(np.abs(x).max()+1e-6)*.7)
    if rg.random()<.5: F=F+np.interp(np.arange(NM),np.linspace(0,NM-1,5),np.random.uniform(-.35,.35,5)).astype(np.float32)
    if rg.random()<.4: b=rg.randint(1,6);k=rg.randint(0,NM-b);F[:,k:k+b]=-1.5
    return F
def clean(a,f=1.,snr=None):
    x=warp(a.astype(np.float32)/32768,f);x=np.pad(x,(1600,1600))
    if snr is not None:
        pw=np.sqrt((x**2).mean());x=x+np.random.randn(len(x)).astype(np.float32)*pw*10**(-snr/20)
    return feats(x/(np.abs(x).max()+1e-6)*.7)
import torch.nn as nn
C=128;DL=[1,1,2,2,3,1]
class Net(nn.Module):
    def __init__(s):
        super().__init__();s.i=nn.Conv1d(NM,C,5,2,2);s.ib=nn.BatchNorm1d(C)
        s.d=nn.ModuleList([nn.Conv1d(C,C,5 if i<5 else 3,1,(2 if i<5 else 1)*d,d,groups=C) for i,d in enumerate(DL)])
        s.p=nn.ModuleList([nn.Conv1d(C,C,1) for _ in DL]);s.b=nn.ModuleList([nn.BatchNorm1d(C) for _ in DL])
        s.o=nn.Conv1d(C,len(P),1);s.dr=nn.Dropout(.1)
    def forward(s,x):
        x=torch.relu(s.ib(s.i(x)))
        for d,p,b in zip(s.d,s.p,s.b): x=x+s.dr(torch.relu(b(p(d(x)))))
        return s.o(x).log_softmax(1)
def batch(fs):
    n=max(len(f) for f in fs);X=np.full((len(fs),n,NM),-8/3,np.float32)
    for i,f in enumerate(fs): X[i,:len(f)]=f
    return torch.from_numpy(X).transpose(1,2),torch.tensor([(len(f)+1)//2 for f in fs])
def ctc(lp,ln,ws):
    t=torch.tensor([IX[p] for w in ws for p in w]);l=torch.tensor([len(w) for w in ws])
    return nn.functional.ctc_loss(lp.permute(2,0,1),t,ln,l,reduction='none',zero_infinity=True)
def swap(w,i): return w[:i]+[SUB[w[i]]]+w[i+1:]
