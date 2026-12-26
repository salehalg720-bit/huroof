from hd import *
import collections
torch.set_num_threads(2);K_=[([r[0][2]],)+tuple(r[1:]) for r in load()];A=[([r[0][2]],)+tuple(r[1:]) for r in pickle.load(open('data/f_asc.pkl','rb')) if r[3] not in HOLD];S=[([r[0][2]],)+tuple(r[1:]) for r in pickle.load(open('data/f_syn.pkl','rb'))];AT=[([r[0][2]],)+tuple(r[1:]) for r in pickle.load(open('data/f_asct.pkl','rb'))]
bad={(sp,i):[(c,p) for c,v,p in s if v<-1.5] for sp,i,h,s in pickle.load(open('data/bad_teach.pkl','rb'))}
SPK=sorted({r[2] for r in K_});random.Random(7).shuffle(SPK);WD=list(range(100));random.Random(8).shuffle(WD)
def tr2(pools,wt,steps,seed):
    # موازنة: نختار الحرف أول، ثم كلمة فيها الحرف
    torch.manual_seed(seed);rg=random.Random(seed);net=Head();opt=torch.optim.AdamW(net.parameters(),1.5e-3,weight_decay=5e-2)
    ix=[{p:[r for r in q if p in r[1]] for p in 'rlsT'} for q in pools]
    for st in range(steps):
        for g in opt.param_groups:g['lr']=1.5e-3*min(1,(st+1)/50)*(.5+.5*np.cos(np.pi*st/steps))+1e-6
        B=[];J=[]
        for i in range(48):
            q=rg.choices(range(len(pools)),wt)[0]
            if i<36:
                p='rlsT'[i%4]
                c=ix[q][p] if len(ix[q][p])>60 else ix[2][p]
                r=rg.choice(c);J.append((i,rg.choice([k for k,x in enumerate(r[1]) if x==p])))
            else: r=rg.choice(pools[q])
            B.append(r)
        X,ln=bt(B,0,True);ws=[b[1] for b in B];net.train();lp=net(X);L=ctc(lp,ln,ws);loss=(L/torch.tensor([len(w) for w in ws])).mean();ii=torch.tensor([i for i,_ in J])
        d=ctc(lp[ii],ln[ii],[swap(ws[i],k) for i,k in J])-L[ii];loss=loss+.7*nn.functional.softplus(2-d).mean()
        opt.zero_grad();loss.backward();nn.utils.clip_grad_norm_(net.parameters(),5.);opt.step()
    return net
if __name__=='__main__':
    OUT={}
    for mode in ('newword','allword'):
        G=[];E=[];TT=[]
        for f in range(4):
            ts=set(SPK[f::4]);hw=set(WD[f::4]) if mode=='newword' else set()
            net=tr2([[r for r in K_ if not r[4] and r[2] not in ts and r[3] not in hw],A,S],[.5,.2,.3],650,f)
            te=[r for r in K_ if r[2] in ts and (not hw or r[3] in hw)]
            G+=[x+(f,) for x in scoreH(net,[r for r in te if not r[4]],0)];E+=[x+(f,) for x in scoreH(net,[r for r in te if r[4]],0)]
            TT+=[x+(f,) for x in scoreH(net,AT,0)]
        OUT[mode]=(G,E,TT);print('==',mode)
        g=lambda o,p:np.array([x[1] for x in o if x[0]==p])
        for p,q in(('r','l'),('l','r')): print(p,'n',len(g(G,p)),'AUC',(g(G,'r')[:,None]>-g(G,'l')[None]).mean().round(3))
        for t,alt in(('r','l'),('l','r'),('s','T'),('T','s')):
            for fr in(3,5):
                s=g(G,t) if t!='T' else g(TT,'T');th=np.percentile(s,fr);neg=-(g(G,alt) if alt!='T' else g(TT,'T'))
                line=f' target {t}: false-wrong {fr}% th {th:.2f} -> detects swapped {100*(neg<th).mean():.0f}%'
                if t=='r':
                    re_=[x[1] for x in E if x[0]=='r' and any(c=='ر' for c,_ in bad.get((x[3],x[2]),[]))];line+=f' | real kid r->l errors {sum(v<th for v in re_)}/{len(re_)}'
                print(line)
    pickle.dump(OUT,open('data/cv.pkl','wb'))
