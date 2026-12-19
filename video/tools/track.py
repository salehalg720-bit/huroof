"""مسار صوت «نشيد الألِف» على شبكة إيقاع ثابتة + خط زمني للفيديو.
كل سطر يبدأ على أول نبضة في المازورة، والترديد مازورة بنفس الطول بتصفيق فقط."""
import numpy as np, json, math, subprocess, sys
sys.path.insert(0, '/home/claude/sing')
from singer import load, analyze, segments, SR, FP
from render import clap, stomp, sparkle, place

BPM = 96; BEAT = 60/BPM; BAR = 4*BEAT
CL = '/home/claude/sing/v2'          # أسطر مريم الجديدة (mp3)
AU = '/home/claude/huroof/assets/audio'
RAW = '/home/claude/sing/raw'

TXT = {'c1':'أنا الألِفْ… حَرْفٌ طَويلْ','c2':'مِثْلَ النَّخيلْ… لا لا أَميلْ','a1':'في أوَّلِ الصَّفِّ أنا','a2':'والباءُ تأتي بَعْدَنا',
 'b1':'أُرْسَمُ بِخَطٍّ مُنْتَظِمْ','b2':'مِنْ فَوْقِ رَأْسي لِلْقَدَمْ','b3':'وَهَمْزَتي قُبَّعَتي','b4':'أَلْبَسُها في رِحْلَتي',
 'b5':'وَمَرَّةً تَحْتي تَكونْ','b6':'هَيّا اسْمَعوا يا سامِعينْ','v1':'نَفْتَحُ فاهًا واسِعًا','v3':'شِفاهُنا مُدَوَّرَةْ','v5':'وَبَسْمَةٌ في وَجْهِنا',
 'e1':'هذا الألِفْ… حَرْفٌ جَميلْ',
 'va':'أَ ، أَ ، أَرْنَبْ … أَ ، أَ ، أَسْنانْ','vu':'أُ ، أُ ، أُمّي … أُ ، أُ ، أُذْني','vi':'إِ ، إِ ، إِصْبَعْ … إِ ، إِ ، إِبْريقْ'}
SCENE = {'c1':'chorus','c2':'chorus','e1':'chorus','a1':'order','a2':'order','b1':'write','b2':'write','b3':'hat','b4':'hat','b5':'hat','b6':'hat',
 'v1':'vowel','v3':'vowel','v5':'vowel','va':'vowel','vu':'vowel','vi':'vowel'}
VOW = {'v1':'a','va':'a','v3':'u','vu':'u','v5':'i','vi':'i'}

def trim(x):
    e = np.convolve(x**2, np.ones(240)/240, 'same'); idx = np.where(e > e.max()*2e-3)[0]
    return x[max(0, idx[0]-120):idx[-1]+240]

def syl(path, n, k):
    """مقطع صوتي واحد من كلمة مفحوصة (مثلاً أَ من أَسَد)."""
    x = load(path); f0, sp, ap, en = analyze(x); a, b = segments(f0, en, n)[k]
    hop = int(SR*FP/1000); y = x[a*hop:b*hop].copy(); f = int(0.012*SR)
    y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); return y

def norm(y, peak=0.8): return y/(np.abs(y).max()+1e-9)*peak

def build():
    V = {k: norm(trim(load(f'{CL}/{k}.mp3'))) for k in TXT if k in ('c1','c2','a1','a2','b1','b2','b3','b4','b5','b6','v1','v3','v5','e1')}
    S = {'a': norm(syl(f'{AU}/w_asad.mp3', 2, 0)), 'u': norm(syl(f'{AU}/w_udhun.mp3', 2, 0)), 'i': norm(syl(f'{RAW}/ila_taht_3.bin', 3, 0))}
    WD = {'a': ['w_arnab', 'w_asnan'], 'u': ['w_ummi', None], 'i': ['w_isba', 'w_ibreeq']}
    Wc = {k: norm(trim(load(f'{AU}/{k}.mp3'))) for k in ['w_arnab','w_asnan','w_ummi','w_isba','w_ibreeq']}
    Wc['udhni'] = norm(trim(load(f'{CL}/udhni.mp3')))
    WD['u'][1] = 'udhni'

    plan = [('intro',)]
    plan += [('line','c1'),('echo','c1'),('line','c2'),('echo','c2'),('line','a1'),('line','a2'),('line','c1'),('line','c2')]
    plan += [('line',k) for k in ['b1','b2','b3','b4','b5','b6']] + [('line','c1',1),('line','c2',1)]
    for _ in range(2):
        plan += [('line','v1'),('vow','va'),('echo','va'),('line','v3'),('vow','vu'),('echo','vu'),('line','v5'),('vow','vi'),('echo','vi')]
    plan += [('line','e1',1),('echo','e1',1),('line','c2',1),('echo','c2',1),('outro',)]

    tl = []; voice_parts = []; t = 0.0; last_bars = 1
    total = 0
    for p in plan:
        k = p[1] if len(p) > 1 else None
        if p[0] in ('intro', 'outro'): total += 2
        elif p[0] == 'line': total += max(1, math.ceil((len(V[k])/SR+0.2)/BAR))
        else: total += 2
    buf = np.zeros(int((total*BAR+2)*SR)); vbuf = np.zeros_like(buf)
    hat = False
    for p in plan:
        kind = p[0]; k = p[1] if len(p) > 1 else None
        if kind == 'intro':
            place(buf, sparkle(0.22), 0.1); tl.append(dict(id='intro', scene='intro', kind='intro', t0=0, t1=2*BAR, text=''))
            for b in range(8): place(buf, clap(0.12) if b % 2 else stomp(0.16), t+b*BEAT)
            t += 2*BAR; continue
        if kind == 'outro':
            tl.append(dict(id='outro', scene='outro', kind='outro', t0=t, t1=t+2*BAR, text=''))
            place(buf, sparkle(0.24), t+0.05); t += 2*BAR; continue
        if k == 'b3': hat = True
        if kind == 'line':
            y = V[k]; bars = max(1, math.ceil((len(y)/SR+0.2)/BAR)); last_bars = bars
            place(vbuf, y, t+0.06)
            e = dict(id=k, scene=SCENE[k], kind='line', t0=round(t,3), t1=round(t+bars*BAR,3), text=TXT[k], hat=hat or (len(p) > 2))
            if k in VOW: e['v'] = VOW[k]
            tl.append(e)
            for b in range(4*bars): place(buf, stomp(0.14) if b % 4 == 0 else (clap(0.1) if b % 2 else np.zeros(1)), t+b*BEAT)
            t += bars*BAR
        elif kind == 'vow':
            v = VOW[k]; w1, w2 = WD[v]
            # مازورتان: (صوت، صوت، كلمة) × 2
            for half, w in enumerate([w1, w2]):
                t0 = t+half*BAR
                place(vbuf, S[v]*0.9, t0+0.04); place(vbuf, S[v]*0.9, t0+BEAT+0.04); place(vbuf, Wc[w], t0+2*BEAT+0.04)
                for b in range(4): place(buf, stomp(0.14) if b == 0 else (clap(0.1) if b % 2 else np.zeros(1)), t0+b*BEAT)
            tl.append(dict(id=k, scene='vowel', kind='line', v=v, t0=round(t,3), t1=round(t+2*BAR,3), w1=round(t+2*BEAT,3), w2=round(t+BAR+2*BEAT,3), text=TXT[k]))
            last_bars = 2; t += 2*BAR
        elif kind == 'echo':
            bars = 2 if k in VOW else last_bars
            prev = tl[-1]
            e = dict(prev); e.update(kind='echo', t0=round(t,3), t1=round(t+bars*BAR,3))
            if 'w1' in e: e['w1'] = round(t-1,3); e['w2'] = round(t-1,3)
            tl.append(e)
            for b in range(4*bars): place(buf, clap(0.2), t+b*BEAT)
            t += bars*BAR
    n = int((t+0.3)*SR)
    mix = buf[:n]*0.9 + vbuf[:n]*1.0
    mix = mix/np.abs(mix).max()*0.92
    # غلاف الصوت للحركة الفم (30 إطار/ث)
    hop = SR//30; env = np.array([np.sqrt(np.mean(vbuf[i:i+hop]**2)) for i in range(0, n, hop)])
    env = np.clip(env/ (np.percentile(env[env > 0.01], 95) if (env > 0.01).any() else 1), 0, 1)
    env = np.round(np.convolve(env, [.25,.5,.25], 'same'), 3)
    return mix, tl, env, t

if __name__ == '__main__':
    import soundfile as sf
    mix, tl, env, T = build()
    sf.write('/home/claude/sing/nasheed_v2.wav', mix.astype(np.float32), SR)
    json.dump({'beat': BEAT, 'T': T, 'tl': tl, 'env': env.tolist()}, open('/home/claude/sing/nasheed_v2.json', 'w'), ensure_ascii=False)
    print('duration', round(T, 1), 'segments', len(tl))
