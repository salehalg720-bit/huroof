import re,glob,hashlib,os,subprocess;from lib import *
AW='''نعم رجل بخير شخص الوقت اليوم صحيح أستطيع شكرا الناس أعلم رائع مرحبا آسف تعال بالطبع العالم الحقيقة الليلة أمي الطريق عمل الجميع جيدة المال الذهاب أرجوك المنزل الحياة انتظر الرجال الله الباب جميل الشرطة السيارة النار عظيم الخير حالك للغاية فتاة كبيرة آسفة الأرض البيت صباح ألم لحظة بالضبط رقم طريق المدينة الرئيس صديقي ساعة غرفة عام الأطفال سنة المدرسة الصباح الماء التحدث الساعة الليل نهاية حياة الواقع الطفل دكتور الهاتف الطعام فريق الفتى اللقاء نظرة النساء العشاء الأسبوع ولد رسالة عائلة القائد المرأة الطبيب اسم النقود الكلام مدينة مساء الشمس ارجوك السماء الزواج أصدقاء مكتب البحر الكتاب الشارع'''.split()
PW='''n a E a m|r a J u l|b i x a j r|S a x sˤ|Q a l w a q t|Q a l j a w m|sˤ a H i H|Q a s t a tˤ i E|S u k r a n|Q a n a s|Q a E l a m|r a Q i E|m a r H a b a n|Q a s i f|t a E a l|b i tˤ a b E|Q a l E a l a m|Q a l H a q i q a|Q a l a j l a|Q u m i|Q a tˤ a r i q|E a m a l|Q a l J a m i E|J a j i d a|Q a l m a l|Q a D a h a b|Q a r J u k|Q a l m a n z i l|Q a l H a j a|Q i n t a D i r|Q a r i J a l|Q a l a h|Q a l b a b|J a m i l|Q a S u r tˤ a|Q a s a j a r a|Q a n a r|E a D i m|Q a l x a j r|H a l u k|l i l G a j a|f a t a|k a b i r a|Q a s i f a|Q a l Q a r dˤ|Q a l b a j t|sˤ a b a H|Q a l a m|l a H D a|b i dˤ a b tˤ|r a q m|tˤ a r i q|Q a l m a d i n a|Q a r a Q i s|sˤ a d i q i|s a E a|G u r f a|E a m|Q a l Q a tˤ f a l|s a n a|Q a l m a d r a s a|Q a sˤ a b a H|Q a l m a Q|Q a t a H a d u T|Q a s a E a|Q a l a j l|n i h a j a|H a j a|Q a l w a q i E|Q a tˤ i f l|d u k t u r|Q a l h a t i f|Q a tˤ a E a m|f a r i q|Q a l f a t a|Q a l i q a Q|n a D r a|Q a n i s a Q|Q a l E a S a Q|Q a l Q u s b u E|w a l a d|r i s a l a|E a Q i l a|Q a l q a Q i d|Q a l m a r Q a|Q a tˤ a b i b|Q i s m|Q a n u q u d|Q a l k a l a m|m a d i n a|m a s a Q|Q a S a m s|Q a r J u k|Q a s a m a Q|Q a z a w a J|Q a sˤ d i q a Q|m a k t a b|Q a l b a H r|Q a l k i t a b|Q a S a r i E'''.split('|')
PW=[coll(w.split()) for w in PW];assert len(AW)==len(PW)==100
def kids():
    c='data/kids.pkl'
    if os.path.exists(c): return pickle.load(open(c,'rb'))
    o=[];seen={}
    for f in sorted(glob.glob('/home/claude/kids/final*/*/*')):
        m=re.match(r'0*(\d+)\s*(_\s*n)?',os.path.basename(f),re.I);sp=int(re.search(r'speaker_(\d+)',f)[1])
        if not m: print('odd',f);continue
        i=int(m[1]);bad=bool(m[2])
        if not 1<=i<=100: print('idx',f);continue
        if not re.fullmatch(r'0*\d+(_N)?\.(wav|mp3)',os.path.basename(f)): print('name',f)
        b=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
        a=np.frombuffer(b,np.int16);h=hashlib.md5(b).hexdigest()
        if h in seen: print('dup',f,seen[h])
        seen[h]=f
        if len(a)<1600 or np.abs(a).max()<50: print('empty',f);continue
        o.append(dict(a=a,i=i-1,bad=bad,sp=sp))
    pickle.dump(o,open(c,'wb'));return o
if __name__=='__main__':
    K_=kids();print(len(K_),len({k['sp'] for k in K_}),sum(k['bad'] for k in K_))
    import collections
    for p in 'rlsT':
        g=collections.Counter((k['bad'],) for k in K_ if p in PW[k['i']]);print(p,dict(g))
    def f0(a):
        x=a.astype(float);n=1024;best=[]
        for s in range(0,len(x)-n,800):
            w=x[s:s+n]*np.hanning(n)
            if (w**2).mean()<.1*(x**2).max()*.05: continue
            r=np.fft.irfft(np.abs(np.fft.rfft(w,4096))**2);l=r[27:200];k=l.argmax()
            if l[k]>.5*r[0]: best.append(16000/(k+27))
        return np.median(best) if best else np.nan
    P0={s:np.nanmedian([f0(k['a']) for k in K_ if k['sp']==s][:20]) for s in sorted({k['sp'] for k in K_})};v=sorted(P0.values());print('pitch per child',[round(x) for x in v])
