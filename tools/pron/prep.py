from kids import *
import teach
R=[k for k in kids() if k['sp']!=64]
# نسخ شبه مكررة: ارتباط الموجة لنفس الكلمة بين طفلين
by={}
for k in R: by.setdefault(k['i'],[]).append(k)
c={}
for i in list(by)[:12]:
    L=by[i];n=65536;F=[]
    for k in L:
        x=k['a'].astype(np.float32)[:n//2];x/=np.sqrt((x**2).sum())+1;F.append(np.fft.rfft(x,n))
    F=np.array(F)
    for a in range(len(L)):
        m=np.abs(np.fft.irfft(F[a]*np.conj(F[a+1:]),n)).max(1) if a+1<len(L) else []
        for b,v in enumerate(m):
            if v>.6: q=(L[a]['sp'],L[a+1+b]['sp']);c.setdefault(q,[]).append(round(float(v),2))
print('near dups',{k:v for k,v in c.items() if k[0]!=k[1]})
teach.BL=0;J=[]
t0=time.time() if 'time' in globals() else 0
for k in R:
    w=AW[k['i']]
    if k['bad'] and any(q in w for q in 'رلس'):
        h,s=teach.T(k['a'],w.replace('آ','ا'));J.append((k['sp'],k['i'],h,s))
pickle.dump(J,open('data/bad_teach.pkl','wb'));print(len(J))
import collections;n=collections.Counter();
for sp,i,h,s in J:
    for ch,v,p in s:
        n[ch,v<-1.5]+=1
        if v<-1.5: print(sp,AW[i],'|',h,ch,round(v,1),end=' ; ')
print(n)
