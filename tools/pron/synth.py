import json,glob,sys,random,time,numpy as np,onnxruntime as ort,pickle
from scipy.signal import resample_poly
# canonical -> variants per voice family
AR=dict(a='a',i='i',u='u',q='q',H='ħ',E='ʕ',x='χ',G='ɣ',Q='ʔ',b='b',t='t',T='θ',J='d ʒ',d='d',D='ð',r='r',z='z',s='s',S='ʃ',f='f',k='k',l='l',m='m',n='n',h='h',w='w',j='j')
AR['sˤ']='s ̪';AR['tˤ']='t ̪';AR['dˤ']='d ˤ'
EN=dict(a='æ|ɑ ː|ʌ',i='ɪ|i ː',u='ʊ|u ː',b='b',t='t',T='θ',J='d ʒ',d='d',D='ð',r='ɾ|ɹ',z='z',s='s',S='ʃ',f='f',k='k',l='l',m='m',n='n',h='h',w='w',j='j')
GB=dict(EN,r='ɹ')
ES=dict(a='a',i='i',u='u',b='b',t='t',T='θ',d='d',r='ɾ|r',s='s',f='f',k='k',l='l',m='m',n='n',x='x',w='w',j='j')
LA={k:v for k,v in ES.items() if k!='T'}
EL=dict(a='a',i='i',u='u',b='b',t='t',T='θ',d='d',D='ð',r='r',z='z',s='s',f='f',k='k',l='l',m='m',n='n',x='x',G='ɣ')
IS=dict(a='a',i='i ː|ɪ',u='u ː|ʏ',T='θ',D='ð',r='r',s='s',f='f',l='l',m='m',n='n',h='h',j='j')
CY=dict(a='a|ɑ ː',i='ɪ|i ː',u='u ː|ʊ',b='b',t='t',T='θ',d='d',D='ð',r='r',s='s',f='f',k='k',l='l',m='m',n='n',h='h',w='w',j='j',x='χ')
SW=dict(a='a',i='i',u='u',b='b',t='t',T='θ',d='d',D='ð',r='r',z='z',s='s',S='ʃ',f='f',k='k',l='l',m='m',n='n',h='h',w='w',j='j')
V={'ar_JO-kareem-medium':(AR,7000),'en_US-libritts_r-medium':(EN,11000),'en_GB-vctk-medium':(GB,3000),'es_ES-sharvard-medium':(ES,2500),'es_ES-davefx-medium':(ES,1200),'es_MX-claude-high':(LA,500),'es_AR-daniela-high':(LA,500),'el_GR-rapunzelina-low':(EL,1200),'is_IS-bui-medium':(IS,700),'is_IS-salka-medium':(IS,700),'is_IS-steinn-medium':(IS,700),'is_IS-ugla-medium':(IS,700),'cy_GB-gwryw_gogleddol-medium':(CY,900),'sw_CD-lanfrica-medium':(SW,1200)}
# real words (canonical; ':' long)
W='''Q a r n a b|r a Q s|r i j a: l|r u m m a: n|x a r u: f|k u r a|d a r r a: J a|w a r d a|q a m a r|sˤ a q r|q i tˤ a: r|b a q a r a|Q a r n a b|sˤ u: r a|s a m a k a|s a j j a: r a|s a r i: r|s a: E a|s i n|s u l l a m|Q a s a d|Q a s n a: n|m u: s a|S a m s|k a Q s|T a E l a b|T a l J|T a l a: T a|T a m a: n i j a|T u: m|T a w b|m u T a l l a T|T u E b a: n|l a j m u: n|l a b a n|l a E b a|l a: |q a l a m|J a m a l|f i: l|b a l a H|m i l E a q a|w a l a d|H a l i: b|x a m s a|t i s E a|s i t t a|s a b E a|Q a r b a E a|f a r a: S a|sˤ i f r|j a s a: r|Q a s f a l|r a q m|x i j a: r a: t|G a z a: l|z a r a: f a|d u b|b a tˤ tˤ a|D i Q b|h i l a: l|f a r a s'''.split('|')
W=[w.split() for w in W]
SW_={'r':'l','l':'r','s':'T','T':'s'}
def word(P,rg):
    C=[c for c in P if c not in 'aiu'];key=[c for c in 'rlsT' if c in P]
    c=lambda:rg.choice(key) if rg.random()<.5 else rg.choice(C)
    v=lambda:rg.choice('aaiu')+(':' if rg.random()<.3 else '')
    if rg.random()<.45:
        for _ in range(9):
            w=list(rg.choice(W))
            w=[(SW_[p] if p in SW_ and rg.random()<.4 else p) for p in w]
            if all(p[0:2].rstrip(':') in P or p in P for p in w): return w
    t=rg.choice(['CV','CVC','CVCV','CVCVC','CVCCV','CVCCVC','CVCVCV','VC','VCVC'])
    return [c() if x=='C' else v() for x in t]
def ids(P,w,m,rg):
    out=[];vs=[i for i,p in enumerate(w) if p.rstrip(':') in ('a','i','u')];st=rg.choice(vs[:2])
    for i,p in enumerate(w):
        L=p.endswith(':');q=rg.choice(P[p.rstrip(':')].split('|')).split()
        if i==st: out.append('ˈ')
        out+=q
        if L and 'ː' not in q: out.append('ː')
    r=[1,0]
    for p in out:
        for i in m[p]: r+=[i,0]
    return r+[2]
def run(name):
    P,n=V[name];d='tts/vits-piper-'+name;f=glob.glob(d+'/*.onnx')[0];c=json.load(open(f+'.json'));m=c['phoneme_id_map']
    so=ort.SessionOptions();so.intra_op_num_threads=1;so.inter_op_num_threads=1
    S=ort.InferenceSession(f,so,providers=['CPUExecutionProvider']);sr=c['audio']['sample_rate'];ns=c['num_speakers']
    rg=random.Random(name);o=[];t=time.time()
    for k in range(n):
        w=word(P,rg);x=ids(P,w,m,rg);sp=k%ns
        fd={'input':np.array([x],np.int64),'input_lengths':np.array([len(x)],np.int64),'scales':np.array([rg.uniform(.3,.8),rg.uniform(1.0,1.7),rg.uniform(.4,.8)],np.float32)}
        if ns>1: fd['sid']=np.array([sp],np.int64)
        a=S.run(None,fd)[0].squeeze()
        a=resample_poly(a,320,441) if sr==22050 else a
        a=a/(np.abs(a).max()+1e-6)*.9
        o.append(((a*32767).astype(np.int16),[p.rstrip(':') for p in w],f'{name}:{sp}'))
        if k==200: print(name,'eta',(time.time()-t)/200*n,flush=True)
    pickle.dump(o,open(f'data/syn_{name}.pkl','wb'));print('done',name,time.time()-t,flush=True)
for n in sys.argv[1:]: run(n)
