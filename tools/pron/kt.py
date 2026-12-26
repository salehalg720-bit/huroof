import sys,time;from kids import *
DROP={64,6,81,55,98,73,86,90,85,96};TE={1,7,10,11,13,51,67,71,9,17,22,25,28,33,53,70,79,95};VA={3,15,20,27,35,46,63,76,84,89}
HW={i-1 for i in(2,13,36,37,43,51,61,100,81,66,25,40,48,60,56,87,91,14,74,85,34,22,82,35)}
Kd=[k for k in kids() if k['sp'] not in DROP]
tup=lambda k:(k['a'],PW[k['i']],k['sp'],k['i'])
def sets(final=False):
    tr=[tup(k) for k in Kd if not k['bad'] and k['sp'] not in TE|VA and k['i'] not in HW]
    return tr,[tup(k) for k in Kd if not k['bad'] and k['sp'] in VA],[tup(k) for k in Kd if not k['bad'] and k['sp'] in TE]
def scores(net,R):
    o=[];net.eval()
    with torch.no_grad():
        for b in range(0,len(R),64):
            B=R[b:b+64];X,ln=batch([clean(r[0]) for r in B]);lp=net(X);ws=[r[1] for r in B];g=ctc(lp,ln,ws)
            for k in range(10):
                ii=[i for i,w in enumerate(ws) if len(w)>k and w[k] in SUB]
                if ii:
                    s=ctc(lp[ii],ln[ii],[swap(ws[i],k) for i in ii])-g[ii];o+=[(ws[i][k],s[j].item(),B[i][3],B[i][2],k) for j,i in enumerate(ii)]
    return o
def rep(o,tag):
    g=lambda p:np.array([x[1] for x in o if x[0]==p] or [np.nan]);r,l,s=g('r'),g('l'),g('s')
    print(f'{tag}: r {100*(r>0).mean():.0f}% (n{len(r)}) l {100*(l>0).mean():.0f}% (n{len(l)}) s {100*(s>0).mean():.0f}% (n{len(s)}) AUC r/l {(r[:,None]>-l[None]).mean():.3f}',flush=True)
if __name__=='__main__':
    name,mins=sys.argv[1],float(sys.argv[2]);torch.set_num_threads(2);random.seed(3);np.random.seed(3);torch.manual_seed(3)
    kt,va,te=sets();A=[r for r in asc('train') if r[3] not in HOLD];sy=syn();AR=[r for r in sy if r[2].startswith('ar_')]
    print(len(kt),len(va),len(te),flush=True);net=Net();net.load_state_dict(torch.load('data/net_hold.pt'))
    opt=torch.optim.AdamW(net.parameters(),1.5e-3,weight_decay=2e-2);rg=random.Random(4);t0=time.time();T=mins*60;st=0;ac=[0,0,0]
    while time.time()-t0<T:
        fr=(time.time()-t0)/T
        for g in opt.param_groups:g['lr']=1.5e-3*min(1,(st+1)/100)*(.5+.5*np.cos(np.pi*fr))+1e-5
        B=[];F=[]
        for _ in range(64):
            u=rg.random()
            if u<.45: b=rg.choice(kt);f=aug(b[0],rg,rg.uniform(.85,1.18))
            elif u<.6: b=rg.choice(A);f=aug(b[0],rg)
            else: b=rg.choice(AR if rg.random()<.4 else sy);f=aug(b[0],rg)
            B.append(b);F.append(f)
        X,ln=batch(F);ws=[b[1] for b in B];net.train();lp=net(X);l=ctc(lp,ln,ws);loss=(l/torch.tensor([len(w) for w in ws])).mean()
        J=[(i,rg.choice(c)) for i,w in enumerate(ws) if (c:=[k for k,p in enumerate(w) if p in SUB])];ii=torch.tensor([i for i,_ in J])
        d=ctc(lp[ii],ln[ii],[swap(ws[i],k) for i,k in J])-l[ii];loss=loss+.5*nn.functional.softplus(2-d).mean()
        opt.zero_grad();loss.backward();nn.utils.clip_grad_norm_(net.parameters(),5.);opt.step();st+=1;ac[0]+=loss.item();ac[1]+=(d>0).float().mean().item();ac[2]+=1
        if st%600==0:
            print(st,round(time.time()-t0),'loss %.3f pair %.3f'%(ac[0]/ac[2],ac[1]/ac[2]));ac=[0,0,0];o=scores(net,va);rep([x for x in o if x[2] not in HW],' val seen words');rep([x for x in o if x[2] in HW],' val NEW words')
    torch.save(net.state_dict(),f'data/net_{name}.pt');o=scores(net,te);rep([x for x in o if x[2] not in HW],'TEST seen words');rep([x for x in o if x[2] in HW],'TEST NEW words')
