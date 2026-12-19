"""محرك غناء بسيط: يأخذ مقطع كلام (صوت مريم) ويلحّنه على نوتات بإيقاع، مع الحفاظ على المخارج.
WORLD vocoder: نحتفظ بالغلاف الطيفي (المخارج) ونستبدل طبقة الصوت والمدة فقط."""
import numpy as np, pyworld as pw, soundfile as sf, subprocess, io

SR = 24000
FP = 5.0  # frame period ms
NOTE = {'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}

def hz(n):
    name, octv = n[:-1], int(n[-1])
    m = 12*(octv+1) + NOTE[name]
    return 440.0 * 2**((m-69)/12)

def load(path):
    raw = subprocess.run(['ffmpeg','-v','error','-i',path,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    # قص الصمت
    e = np.convolve(x**2, np.ones(240)/240, 'same'); th = e.max()*1e-3
    idx = np.where(e > th)[0]
    return x[max(0,idx[0]-120):idx[-1]+120]

def analyze(x):
    f0, t = pw.harvest(x, SR, f0_floor=90, f0_ceil=600, frame_period=FP)
    sp = pw.cheaptrick(x, f0, t, SR)
    ap = pw.d4c(x, f0, t, SR)
    en = np.log(sp.sum(1)+1e-12)
    return f0, sp, ap, en

def segments(f0, en, n):
    """يقسم الكلمة إلى n مقاطع عند أدنى طاقة بين النوى الصوتية."""
    T = len(f0)
    if n == 1: return [(0, T)]
    v = (f0 > 0).astype(float)
    sm = np.convolve(en, np.ones(9)/9, 'same') + 3*np.convolve(v, np.ones(9)/9, 'same')
    cuts = []; lo = int(T*0.12)
    for k in range(1, n):
        c = int(T*k/n); a, b = max(lo, c-int(T*0.22/ (n/2))), min(T-int(T*0.08), c+int(T*0.22/(n/2)))
        if b <= a: cuts.append(c); continue
        cuts.append(a + int(np.argmin(sm[a:b])))
    bounds = [0] + sorted(cuts) + [T]
    return [(bounds[i], bounds[i+1]) for i in range(n)]

def stretch_idx(f0, en, a, b, dur_frames, tail_keep=True):
    """مؤشرات إطارات: الحروف الساكنة بطولها الطبيعي، والإطالة على الحركة (الجزء الصوتي القوي)."""
    seg = np.arange(a, b); L = len(seg)
    if dur_frames <= L:
        return np.linspace(a, b-1, max(1,dur_frames))
    v = f0[a:b] > 0; e = en[a:b]
    steady = v & (e > e[v].max()-2.5) if v.any() else np.zeros(L, bool)
    if steady.sum() < 2:
        return np.linspace(a, b-1, dur_frames)
    s0 = np.argmax(steady); s1 = L - np.argmax(steady[::-1])  # [s0,s1)
    # الحركة الطويلة: نطيل المنطقة الثابتة فقط
    extra = dur_frames - L
    mid = np.linspace(a+s0, a+s1-1, (s1-s0)+extra)
    return np.concatenate([np.arange(a, a+s0), mid, np.arange(a+s1, b)])

def interp(arr, idx):
    i0 = np.floor(idx).astype(int); i1 = np.minimum(i0+1, len(arr)-1); w = (idx-i0)[:,None]
    return arr[i0]*(1-w) + arr[i1]*w

def sing(path, notes, bpm=100, vib=0.25, gain=1.0, split=None, pick=None):
    """notes: [(نوتة, عدد النبضات), ...] لكل مقطع صوتي بالترتيب. نوتة None = يُقال بنبرته."""
    x = load(path); f0, sp, ap, en = analyze(x)
    segs = segments(f0, en, split or len(notes))
    if pick is not None: segs = [segs[i] for i in pick]
    beat = 60.0/bpm; F0, SP, AP = [], [], []
    for (a, b), (nt, beats) in zip(segs, notes):
        dur = int(round(beats*beat*1000/FP))
        idx = stretch_idx(f0, en, a, b, dur)
        s = interp(sp, idx); p = interp(ap, idx)
        vo = (f0[np.clip(np.round(idx).astype(int),0,len(f0)-1)] > 0)
        n = len(idx); t = np.arange(n)*FP/1000
        if nt is None:
            g = f0[np.round(idx).astype(int)]
        else:
            target = hz(nt)
            onset = np.minimum(1, t/0.06)  # انزلاق خفيف للنوتة
            prev = F0[-1][F0[-1] > 0][-1] if F0 and (F0[-1] > 0).any() else target*0.94
            base = prev + (target-prev)*(1-np.exp(-t/0.035))
            vibr = 1 + vib/100*12*0 + (np.minimum(1, np.maximum(0, (t-0.25)/0.2)))*0.012*np.sin(2*np.pi*5.2*t)
            g = base*vibr
        g = np.where(vo, g, 0)
        F0.append(g); SP.append(s); AP.append(p)
    f = np.concatenate(F0); s = np.ascontiguousarray(np.concatenate(SP)); a = np.ascontiguousarray(np.concatenate(AP))
    y = pw.synthesize(f, s, a, SR, FP)
    y = y/ (np.abs(y).max()+1e-9) * 0.85 * gain
    return y

def save(y, path):
    sf.write(path, y.astype(np.float32), SR)
