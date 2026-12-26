import sys,time,onnxruntime as ort;from lib import *
t={}
for l in open(glob.glob('teacher/*/tokens.txt')[0],encoding='utf8'):
    a=l.rstrip('\n').rsplit(' ',1);t[a[0]]=int(a[1])
inv={v:k for k,v in t.items()}
S=ort.InferenceSession(glob.glob('teacher/*/model.int8.onnx')[0],providers=['CPUExecutionProvider'])
A=dict(seven='سبعة',six='ستة',three='ثلاثة',eight='ثمانية',left='يسار',down='أسفل',digit='رقم',options='خيارات',no='لا',cancel='إلغاء',receive='استقبال',two='اثنان',four='أربعة',five='خمسة',nine='تسعة',send='إرسال')
SW={'ر':'ل','ل':'ر','س':'ث','ث':'س'}
def T(a,w):
    x=a.astype(np.float32)/32768;x=np.pad(x,(3200,3200));x=(x-x.mean())/(x.std()+1e-6)
    lp=torch.from_numpy(S.run(None,{'x':x[None]})[0][0]).log_softmax(-1)
    def c(w): return torch.nn.functional.ctc_loss(lp[:,None],torch.tensor([[t[q] for q in w]]),torch.tensor([len(lp)]),torch.tensor([len(w)]),blank=BL,reduction='sum').item()
    g=c(w);ids=lp.argmax(-1).tolist();h=''.join(inv[i] for i,p in zip(ids,[-1]+ids) if i!=p and i!=BL)
    return h,[(ch,c(w[:k]+SW[ch]+w[k+1:])-g,k) for k,ch in enumerate(w) if ch in SW]
if __name__=='__main__':
    R=[r for r in asc('val')+asc('test') if r[3] in A];random.Random(0).shuffle(R)
    x=np.pad(R[0][0].astype(np.float32),3200);x=(x-x.mean())/x.std();l=S.run(None,{'x':x[None]})[0][0];BL=int(np.bincount(l.argmax(-1)).argmax());print('blank',BL,inv[BL])
    o={};he={};t0=time.time()
    for r in R[:int(sys.argv[1])]:
        h,s=T(r[0],A[r[3]]);he.setdefault(r[3],[]).append(h)
        for ch,v,k in s:o.setdefault((r[3],ch,k),[]).append(v)
    print('t',time.time()-t0)
    for k,v in sorted(o.items()):print(k,len(v),'%.0f%%'%(100*np.mean(np.array(v)>0)),'med %.1f'%np.median(v))
    for k,v in he.items():print(k,v[:9])
