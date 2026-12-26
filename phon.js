/* =====================================================================
   حروف — محرك مقارنة الحروف (يشتغل داخل الجهاز، وما يرسل صوت الطفل)
   الفكرة: ما نسأل «وش قال الطفل؟» (تعرّف مفتوح، غلطه كثير)، نسأل:
   «هل الصوت أقرب للكلمة الصحيحة، أو لنفس الكلمة بالإبدال الشائع؟»
   مثل: س م ك ة  مقابل  ث م ك ة.
   الحكم ثلاث درجات: ok صح / unsure غير متأكد (نعيد بلطف) / wrong غلط أكيد
   النموذج في phon.model.js (أوزان 8 بت).
   ===================================================================== */
(function(root){
"use strict";
const SR=16000,NF=512,WL=400,HP=160;
function b64(s){if(typeof Buffer!=='undefined')return new Uint8Array(Buffer.from(s,'base64'));const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u}
let M=null;
function load(J){const raw=b64(J.data);const dv=new DataView(raw.buffer,raw.byteOffset);let o=0;M={P:J.phones,NM:J.nm,layers:{},th:J.th};
 for(const t of J.tensors){const n=t.shape.reduce((a,b)=>a*b,1);const f=new Float32Array(n);
  if(t.q){const rows=t.shape[0],c=n/rows;for(let r=0;r<rows;r++){const s=dv.getFloat32(o,true);o+=4;for(let i=0;i<c;i++)f[r*c+i]=dv.getInt8(o++)*s}}
  else for(let i=0;i<n;i++){f[i]=dv.getFloat32(o,true);o+=4}
  M.layers[t.name]={d:f,s:t.shape}}
 M.win=new Float32Array(WL);for(let i=0;i<WL;i++)M.win[i]=0.5-0.5*Math.cos(2*Math.PI*i/WL);
 const mel=f=>2595*Math.log10(1+f/700),inv=x=>700*(Math.pow(10,x/2595)-1);const a=mel(80),b=mel(7800),pt=[];for(let i=0;i<M.NM+2;i++)pt.push(inv(a+(b-a)*i/(M.NM+1)));
 M.fb=[];for(let m=0;m<M.NM;m++){const w=[];for(let k=0;k<=NF/2;k++){const f=k*SR/NF,v=Math.max(0,Math.min((f-pt[m])/(pt[m+1]-pt[m]),(pt[m+2]-f)/(pt[m+2]-pt[m+1])));if(v>0)w.push([k,v])}M.fb.push(w)}
 return API}
/* تغيير معدل العيّنات بفلتر sinc حتى ما تتشوّه السين (تردداتها عالية) */
function resample(x,from){if(from===SR)return Float32Array.from(x);const r=from/SR,fc=Math.min(1,1/r)*0.95,H=16/Math.min(1,1/r),n=Math.floor(x.length/r),o=new Float32Array(n);
 for(let i=0;i<n;i++){const c=i*r;let s=0,W=0;for(let j=Math.max(0,Math.ceil(c-H));j<=Math.min(x.length-1,Math.floor(c+H));j++){const t=j-c,z=Math.PI*t*fc,w=(Math.abs(z)<1e-6?1:Math.sin(z)/z)*(0.5+0.5*Math.cos(Math.PI*t/H));s+=x[j]*w;W+=w}o[i]=W?s/W:0}
 return o}
function fft(re,im){const n=re.length;for(let i=1,j=0;i<n;i++){let b=n>>1;for(;j&b;b>>=1)j^=b;j^=b;if(i<j){let t=re[i];re[i]=re[j];re[j]=t;t=im[i];im[i]=im[j];im[j]=t}}
 for(let l=2;l<=n;l<<=1){const a=-2*Math.PI/l,h=l>>1;for(let k=0;k<h;k++){const c=Math.cos(a*k),s=Math.sin(a*k);for(let i=k;i<n;i+=l){const p=i+h,tr=re[p]*c-im[p]*s,ti=re[p]*s+im[p]*c;re[p]=re[i]-tr;im[p]=im[i]-ti;re[i]+=tr;im[i]+=ti}}}}
function feats(x){let pk=1e-6;for(const v of x)pk=Math.max(pk,Math.abs(v));const mn=WL+HP*8;const L=Math.max(x.length,mn);const n=1+Math.floor((L-WL)/HP),NM=M.NM,F=new Float32Array(n*NM),e=new Float32Array(n);
 const re=new Float64Array(NF),im=new Float64Array(NF);let mx=-1e9;
 for(let t=0;t<n;t++){re.fill(0);im.fill(0);for(let i=0;i<WL;i++)re[i]=(x[t*HP+i]||0)/pk*0.7*M.win[i];fft(re,im);let s=0;
  for(let m=0;m<NM;m++){let v=0;for(const [k,w] of M.fb[m])v+=w*(re[k]*re[k]+im[k]*im[k]);v=Math.log(v+1e-7);F[t*NM+m]=v;s+=v}e[t]=s/NM;mx=Math.max(mx,e[t])}
 let s=0,c=0;for(let t=0;t<n;t++)if(e[t]>=mx-4){s+=e[t];c++}const mu=s/c;for(let i=0;i<F.length;i++)F[i]=Math.max(F[i]-mu,-8)/3;
 const srt=[...e].sort((a,b)=>a-b);return {F,n,pk,snr:(mx-srt[Math.floor(n*0.1)])*4.343}}
function conv(x,n,ci,W,B,stride,pad,dil,dw){const [co,cg,k]=W.s;const m=Math.floor((n+2*pad-dil*(k-1)-1)/stride)+1,y=new Float32Array(m*co);
 for(let t=0;t<m;t++)for(let o=0;o<co;o++){let s=B.d[o];for(let q=0;q<k;q++){const p=t*stride-pad+q*dil;if(p<0||p>=n)continue;if(dw)s+=W.d[o*k+q]*x[p*ci+o];else{const b=p*ci;for(let i=0;i<cg;i++)s+=W.d[(o*cg+i)*k+q]*x[b+i]}}y[t*co+o]=s}
 return [y,m]}
const relu=y=>{for(let i=0;i<y.length;i++)if(y[i]<0)y[i]=0;return y};
function net(F,n){const l=M.layers,C=l['i.w'].s[0];let [x,m]=conv(F,n,M.NM,l['i.w'],l['i.b'],2,2,1);relu(x);
 for(let i=0;l['p'+i+'.w'];i++){const d=l['d'+i+'.w'],k=d.s[2],dl=M.layers['d'+i+'.w'].dil||[1,1,2,2,3,1][i];const [a]=conv(x,m,C,d,l['d'+i+'.b'],1,(k-1)/2*dl,dl,true);const [b]=conv(a,m,C,l['p'+i+'.w'],l['p'+i+'.b'],1,0,1);relu(b);for(let q=0;q<x.length;q++)x[q]+=b[q]}
 const [y]=conv(x,m,C,l['o.w'],l['o.b'],1,0,1);const K=M.P.length;for(let t=0;t<m;t++){let mx=-1e9;for(let k=0;k<K;k++)mx=Math.max(mx,y[t*K+k]);let s=0;for(let k=0;k<K;k++)s+=Math.exp(y[t*K+k]-mx);s=mx+Math.log(s);for(let k=0;k<K;k++)y[t*K+k]-=s}
 return {lp:y,m,K}}
const la=(a,b)=>a===-Infinity?b:b===-Infinity?a:a>b?a+Math.log1p(Math.exp(b-a)):b+Math.log1p(Math.exp(a-b));
/* احتمال أن يكون الصوت هو هذه السلسلة من الأصوات (CTC) */
function ctc(o,seq){const L=[0];for(const p of seq){L.push(p,0)}const S=L.length;let a=new Float64Array(S).fill(-Infinity);a[0]=o.lp[0];a[1]=o.lp[L[1]];
 for(let t=1;t<o.m;t++){const b=new Float64Array(S).fill(-Infinity);for(let s=0;s<S;s++){let v=a[s];if(s>0)v=la(v,a[s-1]);if(s>1&&L[s]!==0&&L[s]!==L[s-2])v=la(v,a[s-2]);b[s]=v+o.lp[t*o.K+L[s]]}a=b}
 return la(a[S-1],a[S-2])}
function greedy(o){const r=[];let p=0;for(let t=0;t<o.m;t++){let b=0;for(let k=1;k<o.K;k++)if(o.lp[t*o.K+k]>o.lp[t*o.K+b])b=k;if(b&&b!==p)r.push(M.P[b]);p=b}return r}
/* word: {ph:'s a m a k a', at:0, alt:['T']}  ← at = موضع الحرف المستهدف، alt = الإبدالات الشائعة
   alts = كل الصيغ المقبولة للكلمة (فصحى/لهجة) بنفس موضع الحرف */
function judge(samples,rate,word){const x=resample(samples,rate);const f=feats(x);const r={status:'unsure',snr:f.snr,peak:f.pk};
 if(f.pk<0.01||f.snr<8){r.status='silent';return r}
 const o=net(f.F,f.n);const id=p=>{const i=M.P.indexOf(p);if(i<0)throw new Error('صوت غير معروف '+p);return i};
 const forms=(word.forms||[word]).map(w=>({s:w.ph.split(' '),at:w.at}));
 const sc=sub=>Math.max(...forms.map(w=>ctc(o,w.s.map((p,i)=>id(i===w.at&&sub?sub:p)))));
 const good=sc(null);const g=greedy(o);const free=ctc(o,g.map(id));
 let best=-Infinity,alt=null;for(const a of word.alt){const v=sc(a);if(v>best){best=v;alt=a}}
 r.score=good-best;r.alt=alt;r.heard=g.join(' ');r.fit=(Math.max(good,best)-free)/forms[0].s.length;
 const T=M.th[forms[0].s[forms[0].at]+'>'+alt]||M.th.def;
 // كلمة ثانية أو كلام مو واضح: ما نحكم
 if(!g.length||r.fit<M.th.fit){r.status='unsure';r.why='other';return r}
 r.status=r.score>=T.ok?'ok':r.score<=T.wrong?'wrong':'unsure';return r}
const API={load,judge,_f:feats,_net:net,_ctc:ctc,_rs:resample,_g:greedy,get M(){return M}};
if(typeof module!=='undefined'&&module.exports)module.exports=API;else root.HPhon=API;
})(typeof window!=='undefined'?window:globalThis);
