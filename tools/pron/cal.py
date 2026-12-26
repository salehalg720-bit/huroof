import sys;sys.argv=['x','hold'];import ev;from lib import *
for f in (1.,1.3):
    V=ev.scores([r for r in asc('val') if r[3] in HOLD],f);T=ev.scores([r for r in asc('test') if r[3] in HOLD],f)
    for a,b in (('s','T'),('T','s'),('r','l'),('l','r')):
        g=lambda o,p:np.array([x[1] for x in o if x[0]==p])
        th=np.percentile(g(V,a),3) # حد الخطأ من مجموعة المعايرة
        # هدف a: ظلم = نطق a صحيح وحُكم غلط ; كشف = صوت b حقيقي والهدف a
        fa=(g(T,a)<th).mean();det=(-g(T,b)<th).mean();print(f'warp{f} target {a}: th {th:.2f} false-wrong {100*fa:.1f}% (n={len(g(T,a))}) detect {100*det:.1f}% (n={len(g(T,b))})')
