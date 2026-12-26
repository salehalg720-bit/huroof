import sys;from lib import *
torch.set_num_threads(2);net=Net();net.load_state_dict(torch.load(f'data/net_{sys.argv[1]}.pt'));net.eval();words=set(sys.argv[2].split(',')) if len(sys.argv)>2 else HOLD
def scores(R,f=1.,snr=None):
    o=[]
    with torch.no_grad():
        for b in range(0,len(R),64):
            B=R[b:b+64];X,ln=batch([clean(r[0],f,snr) for r in B]);lp=net(X);ws=[r[1] for r in B];g=ctc(lp,ln,ws)
            for k in range(8):
                ii=[i for i,w in enumerate(ws) if len(w)>k and w[k] in SUB]
                if ii:
                    s=ctc(lp[ii],ln[ii],[swap(ws[i],k) for i in ii])-g[ii]
                    o+=[(ws[i][k],s[j].item(),B[i][3],B[i][2],k) for j,i in enumerate(ii)]
    return o
def rep(name,o):
    for p in 'rlsT':
        s=np.array([x[1] for x in o if x[0]==p])
        if len(s): print(f'{name:14s} {p} n={len(s):4d} right={100*(s>0).mean():5.1f}%  p5={np.percentile(s,5):6.2f} p10={np.percentile(s,10):6.2f} med={np.median(s):6.2f}')
def auc(o,a,b):
    A=np.array([x[1] for x in o if x[0]==a]);B=-np.array([x[1] for x in o if x[0]==b])
    return (A[:,None]>B[None]).mean()
if __name__=='__main__':
    H=[r for r in asc('val')+asc('test') if r[3] in words]
    for f,s in((1.,None),(1.3,None),(1.5,None),(1.3,15)):
        o=scores(H,f,s);rep(f'warp{f} snr{s}',o);print('   AUC r/l %.4f s/T %.4f'%(auc(o,'r','l'),auc(o,'s','T')))
    o=scores(H)
    for w in sorted(words):
        for k in range(8):
            s=[x[1] for x in o if x[2]==w and x[4]==k]
            if s:print(w,K[w][k],k,'%.1f%%'%(100*np.mean(np.array(s)>0)),end=' | ')
    print();sp={}
    for x in o: sp.setdefault(x[3],[]).append(x[1]>0)
    print({k:round(100*np.mean(v)) for k,v in sp.items()})
    y=[r for r in syn() if r[2].startswith('en_US') and int(r[2].split(':')[1])>=820][:900];rep('synth new spk',scores(y))
