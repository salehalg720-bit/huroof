"""يعيد توقيت فيديو النشيد على أي تسجيل غناء (Suno أو صوت بشري).
المدخل: ملف الصوت + JSON فيه أسطر الغناء بأوقاتها [{text,start,end}] (من كلمات Suno المتزامنة أو يدوي).
كل سطر يُطابق مقطعه في المشهد حسب ترتيب الكلمات، والفراغات الطويلة تصير «دورك» تلقائياً."""
import json, sys, re, subprocess, numpy as np
sys.path.insert(0,'/home/claude/sing')
from track import TXT, SCENE, VOW
strip=lambda s: re.sub(r'[\u064B-\u0652\u0670ـ،,.!…\s]','',s)
KEYS={strip(v):k for k,v in TXT.items()}
KEYS[strip('وَمَرَّةً تَحْتِي تَكُونْ')]='b5'
def match(text):
    t=strip(text)
    best=max(KEYS, key=lambda k: len(set(k)&set(t))/max(len(set(k)|set(t)),1))
    return KEYS[best]
def build(audio, lines, out_json):
    dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',audio],capture_output=True,text=True).stdout)
    tl=[dict(id='intro',scene='intro',kind='intro',t0=0,t1=lines[0]['start'],text='')]
    hat=False
    for i,l in enumerate(lines):
        k=match(l['text']); hat=hat or k=='b3'
        nxt=lines[i+1]['start'] if i+1<len(lines) else dur
        e=dict(id=k,scene=SCENE.get(k,'chorus'),kind='line',t0=l['start'],t1=l['end'],text=l['text'],hat=hat)
        if k in VOW: e['v']=VOW[k]
        if k in ('va','vu','vi'): e['w1']=l['start']+(l['end']-l['start'])*.45; e['w2']=l['start']+(l['end']-l['start'])*.9
        tl.append(e)
        if nxt-l['end']>1.2:  # فراغ = دور الطفل
            ec=dict(e); ec.update(kind='echo',t0=l['end'],t1=nxt); tl.append(ec)
        else: tl[-1]['t1']=nxt
    tl.append(dict(id='outro',scene='outro',kind='outro',t0=lines[-1]['end'],t1=dur,text=''))
    # غلاف الصوت لحركة الفم
    raw=subprocess.run(['ffmpeg','-v','error','-i',audio,'-ac','1','-ar','24000','-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.float32); hop=800
    env=np.array([np.sqrt(np.mean(x[i:i+hop]**2)) for i in range(0,len(x),hop)]); env=np.clip(env/np.percentile(env,95),0,1)
    json.dump({'beat':0.6,'T':dur,'tl':tl,'env':np.round(env,3).tolist()},open(out_json,'w'),ensure_ascii=False)
    return tl
if __name__=='__main__':
    tl=build(sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3])
    print(len(tl),'segments'); [print(e['id'],e['kind'],round(e['t0'],1)) for e in tl[:6]]
