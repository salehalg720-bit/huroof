import sys,json,base64,struct;from lib import *
mode=sys.argv[1];th=json.load(open('th.json')) if len(sys.argv)>2 else {'def':{'ok':1,'wrong':-3},'fit':-3}
n=Net();n.load_state_dict(torch.load(f'data/net_{mode}.pt'));n.eval()
def fuse(c,b):
    g=b.weight/torch.sqrt(b.running_var+b.eps);return c.weight*g[:,None,None],(c.bias-b.running_mean)*g+b.bias
T=[];buf=b''
def add(nm,w,q=True):
    global buf;w=w.detach().numpy().astype(np.float32);T.append(dict(name=nm,shape=list(w.shape),q=q))
    if q:
        for r in w: s=float(np.abs(r).max())/127+1e-12;buf+=struct.pack('<f',s)+np.round(r/s).astype(np.int8).tobytes()
    else: buf+=w.tobytes()
w,b=fuse(n.i,n.ib);add('i.w',w);add('i.b',b,False)
for i in range(len(DL)):
    add(f'd{i}.w',n.d[i].weight);add(f'd{i}.b',n.d[i].bias,False);w,b=fuse(n.p[i],n.b[i]);add(f'p{i}.w',w);add(f'p{i}.b',b,False)
add('o.w',n.o.weight);add('o.b',n.o.bias,False)
J=json.dumps(dict(phones=P,nm=NM,th=th,tensors=T,data=base64.b64encode(buf).decode()))
open('phon.model.js','w').write('/* أوزان محرك مقارنة الحروف (مولّد آلياً) */\n(function(r,m){if(typeof module!=="undefined"&&module.exports)module.exports=m;else r.PHON_MODEL=m})(typeof window!=="undefined"?window:globalThis,'+J+');\n');print(len(J)//1024,'KB')
