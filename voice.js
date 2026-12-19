/* =====================================================================
   حروف — محرك تحليل النطق (يشتغل داخل المتصفح، بدون أي خدمة مدفوعة)
   يحلّل تسجيل الطفل ويطلع:
   - هل تكلّم فعلاً؟ (مدة الصوت وقوّته)
   - حركة أول مقطع: فتحة (a) أو ضمّة (u) أو كسرة (i) من ترددات الفم (F1/F2)
   الطريقة: LPC لكل إطار صوتي ← جذور كثيرة الحدود ← الترددات (formants)
   التكيّف: كل طفل له «بصمة» تتعلّم من محاولاته (تطبيع Lobanov) فتزيد الدقة مع الاستخدام
   القاعدة: ما نصحّح الطفل إلا إذا كنّا واثقين. إذا الشك عالي نسكت ولا نظلمه.
   ===================================================================== */
(function(root){
"use strict";
const SR=12000,ORDER=12,WIN=0.025,HOP=0.005;

function resample(x,from,to){if(from===to)return Float32Array.from(x);
 // فلتر تمرير منخفض بسيط (متوسط متحرك) قبل التخفيض لتفادي التشويه
 const r=from/to;let y=x;if(r>1){const k=Math.max(1,Math.round(r));y=new Float32Array(x.length);let s=0;for(let i=0;i<x.length;i++){s+=x[i];if(i>=k)s-=x[i-k];y[i]=s/Math.min(i+1,k)}}
 const n=Math.floor(y.length/r),o=new Float32Array(n);for(let i=0;i<n;i++){const p=i*r,j=Math.floor(p),f=p-j;o[i]=y[j]*(1-f)+(y[j+1]||0)*f}return o}

function levinson(R,p){const a=new Float64Array(p+1);a[0]=1;let e=R[0];if(e<=0)return null;
 for(let i=1;i<=p;i++){let acc=R[i];for(let j=1;j<i;j++)acc+=a[j]*R[i-j];const k=-acc/e;const t=a.slice();for(let j=1;j<i;j++)a[j]=t[j]+k*t[i-j];a[i]=k;e*=1-k*k;if(e<=0)return null}return a}

// جذور كثيرة الحدود بطريقة Durand-Kerner (أعداد مركّبة)
function roots(a){const n=a.length-1;const c=Array.from(a,v=>v/a[0]);let re=new Float64Array(n),im=new Float64Array(n);
 for(let i=0;i<n;i++){const ang=2*Math.PI*i/n+0.4;re[i]=0.9*Math.cos(ang);im[i]=0.9*Math.sin(ang)}
 for(let it=0;it<500;it++){let mv=0;
  for(let i=0;i<n;i++){
   // قيمة كثيرة الحدود عند الجذر الحالي (هورنر)
   let vr=c[0],vi=0;for(let k=1;k<=n;k++){const tr=vr*re[i]-vi*im[i]+c[k];vi=vr*im[i]+vi*re[i];vr=tr}
   let dr=1,di=0;for(let j=0;j<n;j++){if(j===i)continue;const xr=re[i]-re[j],xi=im[i]-im[j];const tr=dr*xr-di*xi;di=dr*xi+di*xr;dr=tr}
   const den=dr*dr+di*di||1e-30;const qr=(vr*dr+vi*di)/den,qi=(vi*dr-vr*di)/den;re[i]-=qr;im[i]-=qi;mv=Math.max(mv,Math.abs(qr)+Math.abs(qi))}
  if(mv<1e-10)break}
 return {re,im}}

// معاملات LPC بطريقة Burg (أدق من الارتباط الذاتي في الإطارات القصيرة وأصوات الأطفال الحادة)
function burg(x,p){const n=x.length;let f=Float64Array.from(x),b=Float64Array.from(x);const a=new Float64Array(p+1);a[0]=1;
 for(let m=0;m<p;m++){let num=0,den=0;for(let i=m+1;i<n;i++){num+=f[i]*b[i-1];den+=f[i]*f[i]+b[i-1]*b[i-1]}if(den<=0)return null;const k=-2*num/den;
  const t=a.slice();for(let j=1;j<=m+1;j++)a[j]=t[j]+k*t[m+1-j];
  for(let i=n-1;i>m;i--){const fi=f[i],bi=b[i-1];f[i]=fi+k*bi;b[i]=bi+k*fi}}
 return a}
function formantsOf(frame,sr){sr=sr||SR;const n=frame.length;const w=new Float64Array(n);
 for(let i=0;i<n;i++){const z=(i-(n-1)/2)/((n-1)/2);w[i]=frame[i]*Math.exp(-12*z*z)}// نافذة غاوسية مثل Praat
 const a=burg(w,ORDER);if(!a)return null;const {re,im}=roots(a);const F=[];
 for(let i=0;i<re.length;i++){if(im[i]<=0)continue;const f=Math.atan2(im[i],re[i])*sr/(2*Math.PI);const bw=-Math.log(Math.hypot(re[i],im[i]))*sr/Math.PI;if(f>180&&f<sr/2-150&&bw<600)F.push(f)}
 return F.sort((x,y)=>x-y)}

function pitchOf(fr){const n=fr.length;let e0=0;for(let i=0;i<n;i++)e0+=fr[i]*fr[i];if(e0<=0)return [0,0];
 const lo=Math.floor(SR/600),hi=Math.ceil(SR/70);let best=0,bl=0;
 for(let l=lo;l<=hi&&l<n*0.6;l++){let s=0,e1=0,e2=0;for(let i=0;i+l<n;i++){s+=fr[i]*fr[i+l];e1+=fr[i]*fr[i];e2+=fr[i+l]*fr[i+l]}const c=s/Math.sqrt(e1*e2+1e-12);if(c>best){best=c;bl=l}}
 return [best,bl?SR/bl:0]}

const med=a=>{const s=[...a].sort((x,y)=>x-y);return s.length?s[s.length>>1]:NaN};

/* التحليل الأساسي: يرجع خصائص أول حركة في الكلمة */
function analyze(samples,rate){
 const x0=resample(samples,rate,SR);
 // تطبيع المستوى
 let pk=0;for(const v of x0)pk=Math.max(pk,Math.abs(v));const res={ok:false,peak:pk};if(pk<0.01){res.why='quiet';return res}
 const x=new Float32Array(x0.length);x[0]=x0[0]/pk;for(let i=1;i<x0.length;i++)x[i]=(x0[i]-0.97*x0[i-1])/pk;// pre-emphasis
 const W=Math.round(WIN*SR),H=Math.round(HOP*SR);const fr=[];
 for(let s=0;s+W<=x.length;s+=H){const f=x.subarray(s,s+W);let e=0;for(const v of f)e+=v*v;const raw=x0.subarray(s,Math.min(x0.length,s+Math.round(0.04*SR)));fr.push({s,db:10*Math.log10(e/W+1e-10),raw})}
 if(!fr.length){res.why='short';return res}
 const top=Math.max(...fr.map(f=>f.db));const dbs=fr.map(f=>f.db).sort((p,q)=>p-q);res.snr=top-dbs[Math.floor(dbs.length*0.1)];// نسبة الصوت للإزعاج
 fr.forEach(f=>{if(f.db>top-30){const [c,f0]=pitchOf(f.raw);f.v=c>0.5&&f0>0;f.f0=f0}else f.v=false});
 // مدة الصوت المسموع (أصوات مجهورة)
 const voiced=fr.filter(f=>f.v).length*HOP;res.voiced=voiced;
 if(voiced<0.12){res.why=voiced<0.04?'silent':'short';return res}
 // أول مقطع مجهور طوله ≥ 30ms
 let i=0,run=null;while(i<fr.length){if(fr[i].v){let j=i;while(j<fr.length&&(fr[j].v||(fr[j+1]&&fr[j+1].v)))j++;if((j-i)*HOP>=0.03){run=[i,j];break}i=j}i++}
 if(!run){res.why='short';return res}
 // الحركة = الجزء الأقوى في المقطع (قبل ما يدخل حرف أنفي مثل ن/م)
 const seg=fr.slice(run[0],Math.min(run[1],run[0]+Math.round(0.22/HOP)));const rmax=Math.max(...seg.map(f=>f.db));
 let a=seg.findIndex(f=>f.db>=rmax-6);let b=a;while(b+1<seg.length&&seg[b+1].db>=rmax-6)b++;
 const P=[];for(let k=a;k<=b;k++)if(seg[k].f0)P.push(seg[k].f0);const f0m=med(P)||250;
 // سقف الترددات يتغيّر مع حدّة الصوت: الأطفال سقفهم أعلى
 const FSR=f0m>300?13000:f0m>180?11000:10000;const xf0=resample(samples,rate,FSR);const xf=new Float32Array(xf0.length);xf[0]=xf0[0];for(let q=1;q<xf0.length;q++)xf[q]=xf0[q]-0.97*xf0[q-1];
 const FW=Math.round(0.04*FSR);const tr=[];
 // نتتبّع الترددات من بداية الصوت لأول ١٢٠ms
 for(let k=a;k<seg.length&&k<a+Math.round(0.12/HOP);k+=2){const c=Math.round((seg[k].s+W/2)/SR*FSR);const st=Math.max(0,c-(FW>>1));const F=formantsOf(xf.subarray(st,Math.min(xf.length,st+FW)),FSR);if(!F)continue;
  const c1=F.filter(f=>f>=200&&f<=1400);if(!c1.length)continue;const f1=c1[0];const c2=F.filter(f=>f>f1+150&&f<=4000);if(!c2.length)continue;tr.push([f1,c2[0],k])}
 // الحركة تنتهي لما يطيح F1 فجأة (دخول حرف أنفي مثل ن/م أو إغلاق مثل ب/د)
 let cut=tr.length;let mx=0;for(let q=0;q<tr.length;q++){if(q>=2&&tr[q][0]<0.68*mx&&mx>500){cut=q;break}mx=Math.max(mx,tr[q][0])}
 const use=tr.slice(cut>=4?1:0,cut);const F1=use.map(v=>v[0]),F2=use.map(v=>v[1]);const len=use.length?(use[use.length-1][2]-a+2):0;
 if(F1.length<1){res.why='unclear';return res}
 res.ok=true;res.f1=med(F1);res.f2=med(F2);res.f0=f0m;res.vowelMs=Math.round(len*HOP*1000);res.track=tr.length;return res}

/* التصنيف: فتحة / ضمّة / كسرة
   prof = بصمة الطفل {n, m1,s1,m2,s2} (متوسط وانحراف log F1 و log F2) تتحدّث مع كل محاولة */
const CENT={a:[1.04,-0.07],u:[-0.19,-0.98],i:[-0.77,0.96]};
function classify(r,prof){if(!r||!r.ok)return null;const l1=Math.log(r.f1),l2=Math.log(r.f2);
 // تقدير مطلق (بداية، قبل ما نعرف صوت الطفل): نسبة F2/F1 تفرّق الكسرة، وF1 مقابل F0 تفرّق الفتحة عن الضمّة
 const ratio=r.f2/r.f1,f1f0=r.f0?r.f1/r.f0:r.f1/250;
 const abs={i:(Math.log(ratio)-Math.log(3.6))*3,a:(Math.log(f1f0)-Math.log(2.1))*3+(Math.log(r.f2)-Math.log(1500))*1.5,u:0};
 abs.u=-Math.max(abs.a,0)-Math.max(abs.i,0)*0.8+0.3;
 let sc=abs;let mode='abs';
 if(prof&&prof.n>=6&&(prof.k||3)>=3&&prof.s1>0.05&&prof.s2>0.05){const z=[(l1-prof.m1)/prof.s1,(l2-prof.m2)/prof.s2];mode='adapt';
  sc={};for(const c in CENT){sc[c]=-((z[0]-CENT[c][0])**2+(z[1]-CENT[c][1])**2)}}
 const ord=Object.entries(sc).sort((p,q)=>q[1]-p[1]);
 return {v:ord[0][0],second:ord[1][0],margin:ord[0][1]-ord[1][1],scores:sc,mode}}

// e = الحركة المطلوبة في الكلمة. نوزن كل حركة بالتساوي عشان ما تميل البصمة لو أغلب الكلمات بفتحة
function learn(prof,r,e){if(!r||!r.ok)return prof;prof=prof||{n:0,t:[]};prof.t=(prof.t||[]).concat([[Math.log(r.f1),Math.log(r.f2),e||'?']]).slice(-45);
 const t=prof.t;const cnt={};t.forEach(v=>cnt[v[2]]=(cnt[v[2]]||0)+1);const wt=v=>1/cnt[v[2]];const W=t.reduce((s,v)=>s+wt(v),0);
 const m1=t.reduce((s,v)=>s+wt(v)*v[0],0)/W,m2=t.reduce((s,v)=>s+wt(v)*v[1],0)/W;
 prof.n=t.length;prof.k=Object.keys(cnt).filter(k=>k!=='?').length;prof.m1=m1;prof.m2=m2;
 prof.s1=Math.sqrt(t.reduce((s,v)=>s+wt(v)*(v[0]-m1)**2,0)/W);prof.s2=Math.sqrt(t.reduce((s,v)=>s+wt(v)*(v[1]-m2)**2,0)/W);return prof}

/* الحكم النهائي على الحركة: نحكم بالخطأ فقط إذا الثقة عالية */
const MARGIN={abs:1.2,adapt:1.0},NOISY_DB=38;
function judgeVowel(r,expected,prof){const c=classify(r,prof);if(!c)return {status:'unknown',why:r&&r.why};
 // مكان فيه إزعاج: نعطي النتيجة الصحيحة فقط، وما نحكم بالخطأ
 const noisy=r.snr<NOISY_DB;
 if(c.v===expected)return {status:'ok',c};
 // التوقّع غلط: لازم يكون الفرق واضح عن الحركة الصحيحة
 const gap=c.scores[c.v]-c.scores[expected];
 if(gap>=MARGIN[c.mode]&&!noisy)return {status:'wrong',got:c.v,c,gap};
 if(noisy)return {status:'noisy',got:c.v,c,gap};
 return {status:'unsure',got:c.v,c,gap}}

/* فك تسجيل (Blob) إلى عيّنات */
async function decodeBlob(blob){const buf=await blob.arrayBuffer();const AC=root.OfflineAudioContext||root.webkitOfflineAudioContext||root.AudioContext||root.webkitAudioContext;
 const ctx=new (root.AudioContext||root.webkitAudioContext)();try{const ab=await new Promise((res,rej)=>{const p=ctx.decodeAudioData(buf,res,rej);if(p&&p.then)p.then(res,rej)});
  const ch=ab.getChannelData(0);return {samples:ch,rate:ab.sampleRate}}finally{try{ctx.close()}catch(e){}}}

const API={NOISY_DB,analyze,classify,learn,judgeVowel,decodeBlob,_formantsOf:formantsOf,MARGIN};
if(typeof module!=='undefined'&&module.exports)module.exports=API;else root.HVoice=API;
})(typeof window!=='undefined'?window:globalThis);
