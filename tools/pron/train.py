import sys,time;from lib import *
mode,mins=sys.argv[1],float(sys.argv[2]);torch.set_num_threads(2);random.seed(1);np.random.seed(1);torch.manual_seed(1)
tr=asc('train')
HB={'four','five','nine','send','previous','record','rotate','undo','move','forward','yes','close','next','enter','zoom in','backward'}
if mode.startswith('all'): tr+=asc('val')+asc('test')
elif mode=='B': tr=[r for r in tr if r[3] not in HB]
else: tr=[r for r in tr if r[3] not in HOLD]
SY=syn()
sy=[r for r in SY if mode=='all' or not(r[2].startswith('en_US') and int(r[2].split(':')[1])>=820)]
AR=[r for r in sy if r[2].startswith('ar_')];print(len(AR),len(tr),len(sy),flush=True)
net=Net();print(sum(p.numel() for p in net.parameters()));opt=torch.optim.AdamW(net.parameters(),2e-3,weight_decay=1e-2)
from concurrent.futures import ThreadPoolExecutor
t0=time.time();T=mins*60;st=0;rg=random.Random(2);acc=[0,0,0,0]
while time.time()-t0<T:
    fr=(time.time()-t0)/T;pr=.3+.2*fr
    for g in opt.param_groups: g['lr']=2e-3*min(1,(st+1)/300)*(.5+.5*np.cos(np.pi*fr))+1e-5
    B=[rg.choice(tr) if rg.random()<pr else rg.choice(AR if rg.random()<.4 else sy) for _ in range(64)]
    X,ln=batch([aug(b[0],rg) for b in B]);ws=[b[1] for b in B]
    net.train();lp=net(X);l=ctc(lp,ln,ws);loss=(l/torch.tensor([len(w) for w in ws])).mean()
    if fr>.15:
        J=[(i,rg.choice(c)) for i,w in enumerate(ws) if (c:=[k for k,p in enumerate(w) if p in SUB])]
        ii=torch.tensor([i for i,_ in J]);l2=ctc(lp[ii],ln[ii],[swap(ws[i],k) for i,k in J])
        d=l2-l[ii];loss=loss+.5*nn.functional.softplus(2-d).mean();acc[2]+=(d>0).sum().item();acc[3]+=len(J)
    opt.zero_grad();loss.backward();nn.utils.clip_grad_norm_(net.parameters(),5.);opt.step();st+=1;acc[0]+=loss.item();acc[1]+=1
    if st%200==0: print(st,round(time.time()-t0),'loss %.3f pair %.3f'%(acc[0]/acc[1],acc[2]/max(1,acc[3])),flush=True);acc=[0,0,0,0]
torch.save(net.state_dict(),f'data/net_{mode}.pt')
