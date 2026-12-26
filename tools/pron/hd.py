import sys,time;from kt import *
class Head(nn.Module):
    def __init__(s,L=1,D=160):
        super().__init__();s.w=nn.Parameter(torch.zeros(L));s.ln=nn.LayerNorm(1024);s.i=nn.Linear(1024,D);s.c=nn.ModuleList([nn.Conv1d(D,D,3,1,1) for _ in range(2)]);s.o=nn.Conv1d(D,len(P),1);s.dr=nn.Dropout(.25)
    def forward(s,x): # B,T,1024
        x=torch.relu(s.i(s.dr(s.ln(x)))).transpose(1,2)
        for c in s.c: x=x+torch.relu(c(s.dr(x)))
        return s.o(x).log_softmax(1)
def bt(R,l,tr=False):
    n=max(len(r[0][l]) for r in R);X=np.zeros((len(R),n,1024),np.float32)
    for i,r in enumerate(R):X[i,:len(r[0][l])]=r[0][l]
    X=torch.from_numpy(X);ln=torch.tensor([len(r[0][l]) for r in R])
    if tr: X=X+torch.randn_like(X)*.1*X.std()
    return X,ln
def scoreH(net,R,l):
    o=[];net.eval()
    with torch.no_grad():
        for b in range(0,len(R),64):
            B=R[b:b+64];X,ln=bt(B,l);lp=net(X);ws=[r[1] for r in B];g=ctc(lp,ln,ws)
            for k in range(10):
                ii=[i for i,w in enumerate(ws) if len(w)>k and w[k] in SUB]
                if ii:
                    s=ctc(lp[ii],ln[ii],[swap(ws[i],k) for i in ii])-g[ii];o+=[(ws[i][k],s[j].item(),B[i][3],B[i][2],k) for j,i in enumerate(ii)]
    return o
def train(pools,l,steps,seed=1,lr=1.5e-3,D=160):
    torch.manual_seed(seed);rg=random.Random(seed);net=Head(D=D);opt=torch.optim.AdamW(net.parameters(),lr,weight_decay=5e-2)
    for st in range(steps):
        for g in opt.param_groups:g['lr']=lr*min(1,(st+1)/50)*(.5+.5*np.cos(np.pi*st/steps))+1e-6
        B=[rg.choice(rg.choices(pools,[p[1] for p in PR])[0]) if False else rg.choice(pools[rg.choices(range(len(pools)),WT[:len(pools)])[0]]) for _ in range(48)]
        X,ln=bt(B,l,True);ws=[b[1] for b in B];net.train();lp=net(X);L=ctc(lp,ln,ws);loss=(L/torch.tensor([len(w) for w in ws])).mean()
        J=[(i,rg.choice(c)) for i,w in enumerate(ws) if (c:=[k for k,p in enumerate(w) if p in SUB])];ii=torch.tensor([i for i,_ in J])
        d=ctc(lp[ii],ln[ii],[swap(ws[i],k) for i,k in J])-L[ii];loss=loss+.5*nn.functional.softplus(2-d).mean()
        opt.zero_grad();loss.backward();nn.utils.clip_grad_norm_(net.parameters(),5.);opt.step()
    return net
WT=[.5,.2,.3]
def load():
    K_=pickle.load(open('data/f_kids.pkl','rb'));return K_
def split(K_):
    tr=[r for r in K_ if not r[4] and r[2] not in TE|VA and r[3] not in HW];va=[r for r in K_ if not r[4] and r[2] in VA];te=[r for r in K_ if not r[4] and r[2] in TE];return tr,va,te
if __name__=='__main__':
    torch.set_num_threads(int(sys.argv[1]));tr,va,te=split(load());pools=[tr]
    if len(sys.argv)>2: pools+=[[r for r in pickle.load(open('data/f_asc.pkl','rb')) if r[3] not in HOLD],pickle.load(open('data/f_syn.pkl','rb'))]
    print([len(p) for p in pools],len(va),len(te))
    for l in range(4):
        t=time.time();net=train(pools,l,600);o=scoreH(net,va,l);print('layer',[6,9,12,15][l],round(time.time()-t))
        rep([x for x in o if x[2] not in HW],' val seen words');rep([x for x in o if x[2] in HW],' val NEW words')
