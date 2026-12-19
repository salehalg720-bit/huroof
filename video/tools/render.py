"""يركّب «نشيد الألِف»: غناء مريم على لحن بسيط + تصفيق ومؤثرات، بدون آلات موسيقية.
يطلع نسختين: listen (مريم تغني وتعيد) و sing (مريم تغني ثم فراغ بتصفيق ليردّد الطفل)."""
import numpy as np, json, sys
from singer import sing, SR, save, hz, NOTE

BPM = 100
BEAT = 60/BPM
SHIFT = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].lstrip('-').isdigit() else 0  # نقل المقام بأنصاف درجات
C = sys.argv[2] if len(sys.argv) > 2 else 'clips'      # مجلد المقاطع

def tr(n):
    if n is None: return None
    name, o = n[:-1], int(n[-1]); m = 12*(o+1)+NOTE[name]+SHIFT
    inv = {v:k for k,v in NOTE.items()}; return inv[m % 12] + str(m//12-1)

# كل سطر: قائمة (مقطع, [(نوتة, نبضات)...]) ومجموعها 4 نبضات
W = lambda f: f'/home/claude/huroof/assets/audio/w_{f}.mp3'
MF = sys.argv[3] if len(sys.argv) > 3 else 'mf_b_2'
R = lambda f: f'raw/{f}.bin'
# (ملف, نوتات, تقسيم اختياري (عدد المقاطع, المقاطع المختارة))
LINES = [
 ('alif',  [(R('alif_3'), [('D4',1),('B3',1)]), (R('alif_3'), [('D4',1),('B3',1)])]),
 ('taweel',[(R('harf_taweel_3'), [('C4',1),('C4',1),('E4',.5),('G4',1.5)])]),
 ('down',  [(R(MF), [('G4',1),('F#4',1)]), (R('ila_taht_3'), [('D4',.5),('B3',.5),('G3',1)])]),
 ('a',     [(W('asad'), [('B3',1)], (2,[0])), (W('asad'), [('B3',1)], (2,[0])), (W('arnab'), [('D4',1),('B3',1)])]),
 ('u',     [(W('udhun'), [('C4',1)], (2,[0])), (W('udhun'), [('C4',1)], (2,[0])), (W('udhun'), [('E4',1),('C4',1)])]),
 ('i',     [(R('ila_taht_3'), [('D4',1)], (3,[0])), (R('ila_taht_3'), [('D4',1)], (3,[0])), (W('isba'), [('F#4',1),('D4',1)])]),
 ('alif2', [(R('alif_3'), [('D4',1),('B3',1)]), (R('alif_3'), [('D4',1),('B3',1)])]),
 ('jameel',[(R('harf_jameel_2'), [('C4',1),('C4',1),('A3',.5),('G3',1.5)])]),
]

rng = np.random.default_rng(7)
def clap(amp=0.35):
    n = int(0.09*SR); t = np.arange(n)/SR
    x = rng.standard_normal(n)
    # تصفيق: ضجيج مفلتر بنطاق 1-3 كيلو مع ارتدادات قصيرة
    from scipy.signal import butter, lfilter
    b, a = butter(2, [900/(SR/2), 3200/(SR/2)], 'band'); x = lfilter(b, a, x)
    env = np.exp(-t/0.018)
    for d in (0.008, 0.017):
        k = int(d*SR); env[k:] += 0.6*np.exp(-(t[:n-k])/0.012)
    x = x*env; return amp*x/np.abs(x).max()
def stomp(amp=0.4):
    n = int(0.16*SR); t = np.arange(n)/SR
    f = 120*np.exp(-t/0.05)+45; x = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.06)
    return amp*x
def sparkle(amp=0.18):
    # لمعة قصيرة (مؤثر صوتي، مو لحن): نغمات عالية سريعة متلاشية
    out = np.zeros(int(0.7*SR))
    for i, f in enumerate([2093, 2637, 3136, 4186]):
        n = int(0.4*SR); t = np.arange(n)/SR; s = int(i*0.06*SR)
        out[s:s+n] += np.sin(2*np.pi*f*t)*np.exp(-t/0.09)*(0.8**i)
    return amp*out/np.abs(out).max()

def place(buf, x, at):
    i = int(at*SR); j = min(len(buf), i+len(x)); buf[i:j] += x[:j-i]

def line_audio(parts, gain=1.0):
    seg = []
    for part in parts:
        f, notes = part[0], part[1]; sp = part[2] if len(part) > 2 else (None, None)
        seg.append(sing(f, [(tr(n), b) for n, b in notes], bpm=BPM, gain=gain, split=sp[0], pick=sp[1]))
    return np.concatenate(seg)

def build(mode):
    total = BEAT*(2 + len(LINES)*8 + 2)
    buf = np.zeros(int(total*SR)+SR)
    place(buf, sparkle(), 0)
    t = BEAT*2; marks = []
    vocal = {}
    for key, parts in LINES:
        v = line_audio(parts)
        marks.append({'k': key, 'call': round(t, 3), 'echo': round(t+4*BEAT, 3)})
        place(buf, v*0.95, t)
        for b in range(4):
            place(buf, stomp(0.22) if b % 2 == 0 else clap(0.16), t+b*BEAT)
        te = t+4*BEAT
        if mode == 'listen':
            place(buf, v*0.8, te)
            for b in range(4): place(buf, clap(0.14) if b % 2 else stomp(0.18), te+b*BEAT)
        else:
            # فراغ للطفل: تصفيق خفيف يحفظ الإيقاع
            for b in range(4): place(buf, clap(0.22), te+b*BEAT)
        t += 8*BEAT
    place(buf, sparkle(0.2), t+0.1)
    buf = buf[:int((t+1.2)*SR)]
    buf = buf/np.abs(buf).max()*0.9
    return buf, marks

if __name__ == '__main__':
    for mode in ('listen', 'sing'):
        y, marks = build(mode)
        save(y, f'nasheed_{mode}.wav')
    json.dump({'bpm': BPM, 'beat': BEAT, 'lines': marks}, open('marks.json', 'w'), ensure_ascii=False, indent=1)
    print('ok', len(y)/SR)
