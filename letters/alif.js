/* =====================================================================
   حروف — ملف بيانات حرف الألِف
   كل حرف = ملف مثل هذا. المحركات (القصة، الألعاب، الرسم، التحدي، التقرير)
   في index.html واحدة لكل الحروف. لإضافة حرف: انسخ هذا الملف وغيّر المحتوى.
   أسماء ملفات الصوت: assets/audio/<id>.mp3 (للحروف الجديدة استخدم بادئة الحرف مثل b_)
   ===================================================================== */
"use strict";
window.HL=window.HL||{};
(function(){
/* ---------- 1) القصة ---------- */
const STORY=[
 {t:'في غابةٍ خضراء، يعيشُ حرفٌ طويلٌ اسمُهُ <b>ألِف</b>. يقفُ مستقيماً مثلَ العصا، ولا يميلُ أبداً.',set:'s0'},
 {t:'جاءَهُ <b>أرنبٌ</b> صغيرٌ يبكي ويقول: «ضِعتُ! لا أرى بيتي!»',set:'s1'},
 {t:'قالَ ألِف: «لا تخفْ! أنا أطولُ حرف. اقفزْ فوقي وانظرْ».',set:'s2'},
 {t:'قفزَ الأرنبُ فوقَ رأسِ ألِف… فرأى بيتَهُ خلفَ الشجرة! وقال: «وجدتُ بيتي!»',set:'s3'},
 {t:'فرحَ الأرنبُ، ووضعَ فوقَ رأسِ ألِف قبعةً صغيرة. هذه القبعةُ اسمُها <b>الهمزة</b> ء',set:'s4'},
 {t:'ومن يومِها صارَ <b>ألِفٌ</b> بقبّعتِه أولَ حرفٍ في كلمةِ <b>أَرنب</b>. قُلْ معي: أَرنب!',set:'s5'},
];
function storyScreen(){
 const my=++session;let k=0;
 h(`${topBar('القصة')}<div class="scene" id="scene">
  <img class="tree" src="${A(IMG.tree)}" style="left:14px">
  <img class="home" id="home" src="${A(IMG.house)}" style="left:30px;bottom:72px;opacity:0">
  <img class="tree" src="${A(IMG.tree)}" style="left:48px;width:104px">
  <div class="alifC" id="alc"><div class="hamza">ء</div><div class="body"></div><div class="eyes"><i></i><i></i></div><div class="mouth"></div></div>
  <img class="rab" id="rab" src="${A(IMG.rabbit)}" style="right:-90px;bottom:60px">
  <div class="tear" id="tear" style="right:96px;bottom:150px">💧</div>
 </div>
 <div class="dots" id="dots">${STORY.map((_,i)=>`<i class="${i?'':'on'}"></i>`).join('')}</div>
 <div class="caption" id="cap"></div>
 <button class="btn sky" id="rep">🔊 اسمع مرة ثانية</button>
 ${navRow()}`);
 const rab=$('rab'),alc=$('alc'),home=$('home'),tear=$('tear');
 function set(s){
  if(s==='s0'){rab.style.right='-90px'}
  if(s==='s1'){rab.style.right='70px';rab.style.bottom='60px';tear.style.opacity=1}
  if(s==='s2'){tear.style.opacity=0;alc.style.transform='scale(1.08)';setTimeout(()=>alc.style.transform='',500)}
  if(s==='s3'){rab.style.right='calc(42% - 14px)';rab.style.bottom='222px';home.style.opacity=1;home.style.left='22px'}
  if(s==='s4'){rab.style.right='70px';rab.style.bottom='60px';alc.classList.add('hat');sfx.star()}
  if(s==='s5'){alc.classList.add('hat');home.style.opacity=1;rab.style.right='86px'}
 }
 async function show(i){
  k=i;$('cap').innerHTML=STORY[i].t;set(STORY[i].set);
  [...$('dots').children].forEach((d,j)=>d.className=j===i?'on':'');
  $('nx').textContent=i===STORY.length-1?'خلصت القصة ⭐':'التالي ←';$('pv').style.visibility=i?'visible':'hidden';
  await say('story'+i);
 }
 $('rep').onclick=()=>{sfx.tap();show(k)};
 $('nx').onclick=()=>{if(!tapOk()||my!==session)return;sfx.tap();if(k<STORY.length-1)show(k+1);else{award('story',3);sfx.star();celebrate();goNext()}};
 $('pv').onclick=()=>{if(!tapOk()||my!==session||k===0)return;sfx.tap();resetScene();for(let j=0;j<k-1;j++)set(STORY[j].set);show(k-1)};
 function resetScene(){rab.style.right='-90px';rab.style.bottom='60px';tear.style.opacity=0;home.style.opacity=0;alc.classList.remove('hat')}
 show(0);
}
/* ---------- الأصوات ---------- */
const LIPS={
 v_a:{rx:30,ry:22,t:'افتحْ فمَك'},
 v_u:{rx:13,ry:13,t:'دوِّرْ شفتَيك'},
 v_i:{rx:34,ry:7,t:'ابتسمْ'},
 v_aa:{rx:30,ry:22,t:'افتحْ فمَك ومُدَّ الصوت',long:1}};
const mouthSvg=a=>{const m=LIPS[a];if(!m)return'';return `<div style="display:flex;align-items:center;gap:8px;justify-content:center;margin-top:4px">
<svg width="${m.long?120:84}" height="64" viewBox="0 0 ${m.long?120:84} 64" aria-hidden="true">
<ellipse cx="42" cy="32" rx="${m.rx+9}" ry="${m.ry+9}" fill="#f4a29a"/>
<ellipse cx="42" cy="32" rx="${m.rx}" ry="${m.ry}" fill="#7a2e2a"/>
${m.ry>15?`<ellipse cx="42" cy="${32+m.ry*0.45}" rx="${m.rx*0.55}" ry="${m.ry*0.35}" fill="#e2626b"/>`:''}
${m.long?`<path d="M88 32h24m-7-7l7 7-7 7" stroke="var(--coral)" stroke-width="4" fill="none" stroke-linecap="round"/>`:''}
</svg><span style="font-size:16px;color:#8a7f72">${m.t}</span></div>`};
const NASHEED={listen:'ns_listen',sing:'ns_sing',beat:0.6,lines:[{k:'alif',call:1.20,echo:3.60},{k:'taweel',call:6.00,echo:8.40},{k:'down',call:10.80,echo:13.20},{k:'a',call:15.60,echo:18.00},{k:'u',call:20.40,echo:22.80},{k:'i',call:25.20,echo:27.60},{k:'alif2',call:30.00,echo:32.40},{k:'jameel',call:34.80,echo:37.20}],
 intro:['هيّا نُغنّي <b>نشيدَ الألِف</b>! اسمعْ أوّلاً، وصفّقْ معي 👏','ns_intro'],turn:['الآنَ <b>دورُك</b>! أنا أُغنّي، وأنتَ تُردّدُ بعدي','ns_turn'],done:['ما أجملَ صوتَك! ربحتَ النجوم ⭐','ns_done']};
const SND=[{g:'أَ',a:'v_a',w:'أَرْنَب',i:'rabbit',n:'فتحة'},{g:'أُ',a:'v_u',w:'أُذُن',i:'ear',n:'ضمّة'},{g:'إِ',a:'v_i',w:'إِصْبَع',i:'finger',n:'كسرة'},{g:'مَا',pre:'م',a:'v_aa',w:'ماما',i:null,n:'مدّ'}];
/* ---------- 1ب) تعرّف على ألِف: قصة تفاعلية تشرح الأصوات ---------- */
const MEET=[
 {t:'مرحباً! أنا <b>ألِف</b>! أنا حرفٌ من الحروف. قُلْ معي: <b>ألِف</b>!',st:'hi',turn:'n_alif'},
 {t:'أنا <b>طويلٌ ومستقيم</b> مثلُ العصا. قُمْ، وقِفْ مثلي!',st:'tall'},
 {t:'عندي <b>قبّعةٌ صغيرة</b> اسمُها <b>الهمزة</b> ء. حين ألبسُها، أتكلّم!',st:'hat'},
 {t:'<b>الفتحة</b>: عصاً صغيرةٌ <b>فوق</b>. تقولُ لك: <b>افتحْ فمَك كبيراً</b>! <b>أَ</b>',st:'a',s:0},
 {t:'<b>الضمّة</b>: مثلُ واوٍ صغيرة. تقولُ لك: <b>دوّرْ شفتيك</b> كأنّك تنفخُ شمعة! <b>أُ</b>',st:'u',s:1},
 {t:'<b>الكسرة</b>: عصاً صغيرةٌ <b>تحت</b>. تقولُ لك: <b>ابتسمْ</b>! <b>إِ</b>',st:'i',s:2},
 {t:'لعبةُ الفم: فمٌ مفتوح <b>أَ</b>، شفتانِ مدوّرتان <b>أُ</b>، ابتسامة <b>إِ</b>',st:'drill'},
 {t:'دورُك! اضغطْ على <b>القبّعاتِ الثلاث</b> واحدةً واحدة.',st:'play',game:1},
 {t:'أحسنت! صرتَ صديقي. أنا ألِف وأقول: <b>أَ أُ إِ</b>. هيّا نلعب!',st:'bye'},
];
const HATS={a:{h:'ءَ',low:0},u:{h:'ءُ',low:0},i:{h:'ءِ',low:1}};
function meetScreen(){
 const my=++session;let k=0,pg=0;const tried=new Set();
 preload(['m0','m1','m2','m3','m4','m5','m6','m7','m8','m_more','m_turn','m_good','n_alif','g_a','g_u','g_i','v_a','v_u','v_i']);
 h(`${topBar('تعرّف على ألِف')}
 <div class="mstage" id="stg">
  <div class="mturn" id="turn">🎤 دورك! قُلْها</div>
  <div class="mboard" id="brd"></div>
  <img class="mfr" id="fr" alt="">
  <div class="mline" id="ln"></div>
  <div class="mmim" id="mim">م</div>
  <div class="malif" id="ma"><div class="mhat" id="hat"></div><div class="body"></div><div class="eyes"><i></i><i></i></div><i class="cheek" style="left:6px"></i><i class="cheek" style="right:6px"></i><div class="mm" id="mm"></div></div>
 </div>
 <div class="dots" id="dots">${MEET.map((_,i)=>`<i class="${i?'':'on'}"></i>`).join('')}</div>
 <div class="caption" id="cap"></div>
 <div id="hats" class="hats hidden">${['a','u','i'].map(x=>`<button data-x="${x}">${glyph(SND[{a:0,u:1,i:2}[x]].g,46)}<small>${{a:'😮 فتحة',u:'😗 ضمّة',i:'😁 كسرة'}[x]}</small></button>`).join('')}</div>
 <button class="btn sky" id="rep">🔊 اسمع مرة ثانية</button>
 ${navRow()}`);
 const ma=$('ma'),mm=$('mm'),hat=$('hat'),brd=$('brd'),fr=$('fr');
 const VI={a:0,u:1,i:2};
 function pose(x){ // يجهّز ألِف لصوت معيّن
  $('mim').classList.toggle('on',x==='aa');ma.style.right=x==='aa'?'calc(14% + 96px)':'24%';
  const H=HATS[x];ma.classList.toggle('hat',!!H);ma.classList.toggle('low',!!(H&&H.low));
  if(H)hat.textContent=H.h;
  const v=SND[VI[x]];brd.innerHTML=glyph(v.g,82);brd.classList.add('on');
  if(v.i){fr.src=A(IMG[v.i]);fr.classList.remove('on');void fr.offsetWidth;setTimeout(()=>fr.classList.add('on'),150)}else fr.classList.remove('on')}
 async function talk(id,mouth){mm.className='mm '+(mouth||'talk');await say(id);mm.className='mm'}
 async function sound(x,me){ma.classList.remove('jump');void ma.offsetWidth;ma.classList.add('jump');await talk(SND[VI[x]].a,x);return me===pg}
 function scene(st){
  ma.classList.remove('low');$('ln').classList.remove('on');$('mim').classList.remove('on');fr.classList.remove('on');brd.classList.remove('on');ma.style.right='24%';
  if(st==='hi'||st==='tall'){ma.classList.remove('hat')}
  if(st==='hi'){ma.classList.add('jump');brd.innerHTML='<span style="font-size:96px;color:var(--coral)">ا</span>';brd.classList.add('on')}
  if(st==='tall'){ma.classList.remove('stretch');void ma.offsetWidth;ma.classList.add('stretch');setTimeout(()=>$('ln').classList.add('on'),300);brd.innerHTML='<span style="font-size:96px;color:var(--coral)">ا</span>';brd.classList.add('on')}
  if(st==='hat'){hat.innerHTML='ء';ma.classList.add('hat');sfx.star();brd.innerHTML='<span style="font-size:90px">ء</span>';brd.classList.add('on')}
  if(HATS.hasOwnProperty(st))pose(st);
  if(st==='play'){ma.classList.remove('hat');brd.classList.remove('on')}
  if(st==='drill'){ma.classList.add('hat')}
  if(st==='bye'){ma.classList.add('hat');hat.innerHTML='ء';brd.innerHTML=`<div style="display:flex;gap:6px;direction:rtl">${SND.slice(0,3).map(x=>glyph(x.g,40)).join('')}</div>`;brd.classList.add('on');ma.classList.add('jump')}
 }
 async function show(i){const me=++pg;k=i;const p=MEET[i];
  $('cap').innerHTML=p.t;[...$('dots').children].forEach((d,j)=>d.className=j===i?'on':'');
  $('pv').style.visibility=i?'visible':'hidden';$('nx').textContent=i===MEET.length-1?'هيّا نتمرّن ⭐':'التالي ←';
  $('hats').classList.toggle('hidden',!p.game);$('turn').classList.remove('on');
  if(p.game)$('nx').disabled=tried.size<3;else $('nx').disabled=false;
  scene(p.st);
  await talk('m'+i);if(me!==pg||my!==session)return;
  const ok=()=>me===pg&&my===session;
  async function yourTurn(clip,mouth){ // الطفل ما يقرأ: الصوت يقول له دوره، ثم مهلة يقولها، ثم النموذج الصحيح
   await talk('m_turn');if(!ok())return false;$('turn').classList.add('on');await sleep(2300);if(!ok())return false;$('turn').classList.remove('on');
   await talk(clip,mouth);if(!ok())return false;await talk('m_good');return ok()}
  if(p.turn){if(!await yourTurn(p.turn))return}
  if(p.s!==undefined){const x=p.st;
   await sound(x,me);if(!ok())return;
   await yourTurn(SND[VI[x]].a,x)}
  if(p.st==='drill'){for(const x of ['a','u','i']){if(!ok())return;pose(x);await talk('g_'+x,x);if(!ok())return;$('turn').classList.add('on');await sleep(1700);$('turn').classList.remove('on')}if(ok())await talk('m_good')}
  if(i===MEET.length-1){for(const x of ['a','u','i']){if(!ok())return;pose(x);await sound(x,me);await sleep(200)}if(ok())scene('bye')}
 }
 ma.onclick=()=>{const p=MEET[k];if(p.s!==undefined){sfx.tap();sound(p.st,pg)}else{ma.classList.remove('jump');void ma.offsetWidth;ma.classList.add('jump');sfx.pop()}};
 [...$('hats').children].forEach(b=>b.onclick=async()=>{if(my!==session)return;sfx.tap();const x=b.dataset.x;++pg;const me=pg;tried.add(x);b.classList.add('tried');pose(x);
   if(tried.size>=3){$('nx').disabled=false;$('nx').classList.add('pop')}
   const fin=await sound(x,me);if(fin&&tried.size<3)await say('m_more')});
 $('rep').onclick=()=>{sfx.tap();show(k)};
 $('nx').onclick=()=>{if(!tapOk()||my!==session||$('nx').disabled)return;sfx.tap();if(k<MEET.length-1)show(k+1);else{award('meet',3);sfx.star();celebrate();goNext()}};
 $('pv').onclick=()=>{if(!tapOk()||my!==session||k===0)return;sfx.tap();show(k-1)};
 show(0);
}
const MOUTH=`<svg viewBox="-70 0 290 230" width="100%" style="max-width:260px;display:block;margin:0 auto" aria-label="مخرج الهمزة من أقصى الحلق">
 <path d="M70 20 Q150 0 175 60 Q182 80 190 92 Q196 100 186 104 L180 106 Q186 112 180 118 Q184 126 176 128 Q180 138 170 144 Q150 152 140 150 L138 175 Q138 200 150 225 L75 225 Q90 190 85 165 Q40 150 40 95 Q40 40 70 20 Z" fill="#FFE2CC" stroke="#2B2D42" stroke-width="3" stroke-linejoin="round"/>
 <path d="M178 106 Q150 100 120 104 Q100 108 100 125 L100 225" fill="none" stroke="#2B2D42" stroke-width="2.5" stroke-dasharray="5 4"/>
 <path d="M176 128 Q150 120 128 124 Q114 128 114 145 L114 225" fill="none" stroke="#2B2D42" stroke-width="2.5" stroke-dasharray="5 4"/>
 <path d="M172 118 Q140 106 118 116 Q108 122 110 132" fill="#FF9AA5" stroke="#d4493b" stroke-width="2"/>
 <circle cx="107" cy="150" r="7" fill="#FF6B5B"><animate attributeName="r" values="6;10;6" dur="1.2s" repeatCount="indefinite"/></circle>
 <circle cx="107" cy="150" r="10" fill="none" stroke="#FF6B5B" stroke-width="2"><animate attributeName="r" values="10;26" dur="1.2s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="1.2s" repeatCount="indefinite"/></circle>
 <path d="M112 146 Q150 128 192 110" fill="none" stroke="#4CB8F0" stroke-width="3" stroke-dasharray="6 6"><animate attributeName="stroke-dashoffset" values="24;0" dur=".8s" repeatCount="indefinite"/></path>
 <path d="M98 152 L56 160" stroke="#2B2D42" stroke-width="2"/><text x="52" y="166" font-size="15" font-weight="800" fill="#2B2D42" font-family="Baloo">أقصى الحلق</text>
 <text x="196" y="100" font-size="22" font-weight="800" fill="#FF6B5B" font-family="Baloo">ء</text></svg>`;

HL.alif={
 id:'alif',ch:'ا',nm:'الألِف',nm2:'ألِف',big:'أ',
 forms:'اأإ',                    // أشكال الحرف اللي تُقبل في الفقاعات وأسئلة الشكل
 hamzaKey:'ء',                   // الحرف اللي نراقبه في تحليل النطق
 // الكلمات: w بدون تشكيل، d بالتشكيل، k مفتاح المقارنة، i صورة، a صوت، h الحركة الأولى
 words:[
  {w:'أرنب',d:'أَرْنَب',k:'أرنب',i:'rabbit',a:'w_arnab',h:'a'},
  {w:'أسد',d:'أَسَد',k:'أسد',i:'lion',a:'w_asad',h:'a'},
  {w:'أُذُن',d:'أُذُن',k:'أذن',i:'ear',a:'w_udhun',h:'u'},
  {w:'إِصْبَع',d:'إِصْبَع',k:'إصبع',i:'finger',a:'w_isba',h:'i'},
  {w:'أناناس',d:'أَناناس',k:'أناناس',i:'pine',a:'w_ananas',h:'a'},
  {w:'أنف',d:'أَنْف',k:'أنف',i:'nose',a:'w_anf',h:'a'},
  {w:'أسنان',d:'أَسْنان',k:'أسنان',i:'teeth',a:'w_asnan',h:'a'},
  {w:'أمّي',d:'أُمّي',k:'أمي',i:'mom',a:'w_ummi',h:'u'},
  {w:'إبريق',d:'إِبْريق',k:'إبريق',i:'teapot',a:'w_ibreeq',h:'i'},
  {w:'إسعاف',d:'إِسْعاف',k:'إسعاف',i:'ambulance',a:'w_isaaf',h:'i'},
 ],
 sounds:SND,lips:LIPS,
 stations:[
  {id:'story',L:0,nm:'القصة',sub:'ألِف الطويل والأرنب الضايع',ic:'book'},
  {id:'meet',L:0,nm:'تعرّف على ألِف',sub:'الفتحة والضمّة والكسرة: أَ أُ إِ',ic:'star'},
  {id:'sounds',L:1,nm:'تمرين الأصوات',sub:'اسمع الصوت واختر شكله',ic:'game'},
  {id:'nasheed',L:1,nm:'نشيد الألِف',sub:'غنِّ وصفّق وردّد',ic:'spark',soft:1},
  {id:'pics',L:1,nm:'لعبة الصور',sub:'وش يبدأ بالألِف؟',ic:'search'},
  {id:'song',L:2,nm:'اسمع وردّد',sub:'قُلها صح مع فهيم',ic:'mic'},
  {id:'bubbles',L:2,nm:'لعبة الفقاعات',sub:'افقع كل ألِف',ic:'spark'},
  {id:'trace',L:3,nm:'ارسم الألِف',sub:'من فوق لتحت',ic:'target'},
  {id:'mission',L:3,nm:'نشاط منزلي',sub:'مع ماما أو بابا',ic:'house'},
  {id:'test',L:4,nm:'تحدّي الإتقان',sub:'اربح كأس الألِف',ic:'trophy'},
 ],
 lessons:[
  {nm:'أتعرّفُ على ألِف',min:8,goal:'يعرفُ اسمَ الحرفِ وشكلَه، ويسمعُ أصواتَه الأربعة',home:'اسألوه: ما اسمُ هذا الحرف؟ وكيف يقولُه بالفتحة؟',skill:'تمييز الحرف وأصواته'},
  {nm:'أسمعُ وأُميّز',min:8,goal:'يُميّزُ أَ أُ إِ والمدّ بالسمع، ويعرفُ الكلماتِ التي تبدأُ بالألِف',home:'قولوا كلمة (أرنب، موز، أسد) واسألوه: هل تبدأ بالألِف؟',skill:'الوعي الصوتي'},
  {nm:'أنطقُ وأُميّزُ الشكل',min:10,goal:'ينطقُ كلماتِ الألِف نطقاً صحيحاً، ويجدُ الألِفَ بين الحروفِ المتشابهة',home:'اقرؤوا معه لوحات الشارع أو العلب، وخلّوه يدلّ على الألِف',skill:'النطق والتمييز البصري'},
  {nm:'أكتبُ وأنشط',min:12,goal:'يكتبُ الألِفَ من فوقُ إلى تحت ويضعُ الهمزة، وينفّذُ نشاطاً منزلياً',home:'اطبعوا أوراق النشاط، وخلّوه يتتبّع الألِف بالقلم',skill:'الكتابة الأوليّة'},
  {nm:'أُتقِن',min:5,goal:'يجتازُ تحدّيَ الإتقان ويحصلُ على شهادة الألِف',home:'احتفلوا معه بالشهادة، وذكّروه بالمراجعة بعد يوم و٣ أيام وأسبوع',skill:'الإتقان والتثبيت'},
 ],
 map:{hi:['أهلاً يا بطل! اليومَ نتعلّمُ حرفَ <b>الألِف</b>. اضغطْ على المحطةِ التي تلمع','map_hi'],hero:['أنتَ بطلُ الألِف!','map_hero']},
 snd:{q:'snd_q',no:'snd_no',done:['رائع! عرفتَ كلَّ أصواتِ الألِف ⭐','snd_done']},
 pics:{q:['أيُّ صورةٍ تبدأُ بحرفِ الألِف؟','pics_q'],no:'pics_no',done:'pics_done'},
 nasheed:NASHEED,
 echo:{intro:'e_intro',done:['ربحتَ النجوم! هيّا إلى لعبةِ الفقاعات ⭐','song_done'],mouth:'e_mouth',
  mouthSvg:MOUTH,mouthBtn:'👄 شوف كيف يطلع صوت الهمزة',
  mouthText:'الهمزةُ <b style="color:var(--coral)">ء</b> تخرجُ من <b>أقصى الحلق</b>: نُغلقُ الحلقَ قليلاً ثمّ نفتحُه فجأةً: <b>أَ</b>'},
 bubbles:{pool:['ا','أ','إ','ا','أ','ب','ل','ت','ن','ك','م'],intro:['افقعِ الفقاعاتِ التي فيها <b>ألِف</b>: ا أ إ','bub_intro'],
  done:['ممتاز! فقعتَ كلَّ الألِفات ⭐','bub_done'],other:['هذا حرفٌ آخر. ابحثْ عن الحرفِ الطويلِ المستقيم','bub_other'],
  hint:{'ل':['هذا حرفُ <b>اللام</b>، له ذيلٌ من تحت. الألِفُ مستقيمٌ فقط','bub_lam']}},
 // الرسم: خطوات بالترتيب. نقاط line/path نسبة من عرض وارتفاع اللوحة (0..1)
 trace:{intro:['ضعْ إصبعَكَ على النجمة، وانزلْ إلى الأسفلِ بخطٍّ مستقيم','tr_intro'],
  steps:[
   {k:'stroke',pts:[[.5,.24],[.5,.86]],reps:3,
    ok:[['أحسنت! هيّا، ارسمِ الألِفَ من جديد','tr_ok1'],['اقتربت! واحدةٌ بعد','tr_ok2']],
    bad:{up:['نرسمُ الألِفَ <b>من فوقُ إلى تحت</b>. ابدأْ من النجمة','tr_up'],start:['ابدأْ من النجمةِ في الأعلى','tr_start'],end:['أكملْ حتى تصلَ إلى الأسفل','tr_end'],off:['اجعلْهُ مستقيماً، لا يميل','tr_straight']}},
   {k:'tap',at:[.5,.24],dy:-50,glyph:'ء',say:['رائع! الآن ضعْ له القبعة: اضغطْ فوقَ رأسِه','tr_hamza'],miss:['ضعِ القبعةَ فوقَ رأسِ الألِف، في الدائرةِ الزرقاء','tr_circle']},
  ],
  done:['لبسَ الألِفُ قبعتَه! صارَ عندَه <b>همزة</b> ⭐','tr_done']},
 mission:{intro:'mi_intro',done:'mi_done',pdf:'assets/alif-worksheets.pdf',pdfName:'huroof-alif-worksheets.pdf',
  items:[{t:'قِفْ مستقيماً مثلَ حرفِ الألِف، وارفعْ يديكَ إلى الأعلى',i:'target'},{t:'دوّر في البيت على شي يبدأ بالألِف (إبريق؟ أناناس؟ أرنب لعبة؟) وقُلْ اسمَه بصوتٍ عالٍ',i:'search'},{t:'ارسم ألِف كبير على ورقة، وحط له همزة فوق',i:'star'},{t:'اطبعوا أوراق النشاط ولوّنوها: تتبّع الألِف، لوّن الألِف، ولوّن الصور اللي تبدأ بالألِف',i:'book',pdf:1}]},
 test:{
  shape:{q:['اضغطْ على حرفِ <b>الألِف</b>','t_tap'],fix:'t_this_alif',sets:[['ا','ب','ل'],['أ','ت','ن'],['إ','ك','ل']]},
  haraka:[{w:'أُذُن',i:'ear',v:'t_q_udhun',a:'أُ'},{w:'إِصْبَع',i:'finger',v:'t_q_isba',a:'إِ'},{w:'أرنب',d:'أَرْنَب',i:'rabbit',v:'t_q_arnab',a:'أَ'},
   {w:'أنف',d:'أَنْف',i:'nose',v:'t_q_anf',a:'أَ'},{w:'أمّي',d:'أُمّي',i:'mom',v:'t_q_ummi',a:'أُ'},{w:'إبريق',d:'إِبْريق',i:'teapot',v:'t_q_ibreeq',a:'إِ'}],
  harakaOpts:['أَ','إِ','أُ'],
  done:{pass:'t_pass',review:'t_review',fail:'t_fail'}},
 skills:['تمييز شكل الحرف','أصوات الألِف (أَ أُ إِ مَا)','كلمات تبدأ بالألِف'],
 cert:'أتقنَ حرفَ الألِف: شكلَه وأصواتَه أَ أُ إِ والمدّ، وكتابتَه',
 screens:{story:storyScreen,meet:meetScreen},
};
})();
