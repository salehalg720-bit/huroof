import sys,onnx,time,onnxruntime as ort;from kt import *
LY=[5,8,11,14]
def mk():
    f='data/enc15.onnx'
    if not os.path.exists(f):
        onnx.utils.extract_model(glob.glob('teacher/*/model.int8.onnx')[0],f,['x'],[f'/model/encoder/layers.{i}/ffn_residual/Add_output_0' for i in LY],check_model=False)
    return ort.InferenceSession(f,providers=['CPUExecutionProvider'])
def norm(x): x=np.pad(x,(2400,2400));return ((x-x.mean())/(x.std()+1e-6)).astype(np.float32)
def run(R,out):
    S=mk();o=[];t=time.time()
    for j,(a,w,sp,i,bad) in enumerate(R):
        F=S.run(None,{'x':norm(a.astype(np.float32)/32768)[None]});o.append(([f[0].astype(np.float16) for f in F],w,sp,i,bad))
        if j%500==99: print(out,j,len(R),round(time.time()-t),flush=True)
    pickle.dump(o,open(out,'wb'));print('done',out,time.time()-t,flush=True)
if __name__=='__main__':
    rg=random.Random(5)
    run([(k['a'],PW[k['i']],k['sp'],k['i'],k['bad']) for k in Kd],'data/f_kids.pkl')
    A=asc('train');rg.shuffle(A);run([(r[0],r[1],r[2],r[3],False) for r in A[:2400]],'data/f_asc.pkl')
    A=[r for r in asc('test') if r[3] in HOLD];rg.shuffle(A);run([(r[0],r[1],r[2],r[3],False) for r in A[:500]],'data/f_asct.pkl')
    s=[r for r in syn() if r[2].startswith('ar_')];
    run([((warp(r[0].astype(np.float32),rg.uniform(1,1.35))).clip(-32768,32767).astype(np.int16),r[1],r[2],None,False) for r in s[:2000]],'data/f_syn.pkl')
