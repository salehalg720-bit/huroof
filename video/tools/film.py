"""يصوّر الفيديو إطار إطار من الصفحة ويرمّزه بمشاهد منفصلة ثم يدمجها مع الصوت."""
import asyncio, json, subprocess, os, base64, sys
from playwright.async_api import async_playwright
D=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/home/claude/sing/nasheed_v2.json'));FPS=30;OUT='/home/claude/sing/film';os.makedirs(OUT,exist_ok=True)
T=D['T']+0.3;N=int(T*FPS);CH=600  # إطارات لكل مقطع
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1280,'height':720})
        await pg.goto('http://localhost:8765/video/nasheed_alif.html')
        await pg.evaluate('(a)=>setup(a[0],a[1],30,a[2])',[D['tl'],D['env'],D['beat']])
        files=[]
        for ci,s in enumerate(range(0,N,CH)):
            e=min(N,s+CH);tmp=f'{OUT}/part{ci:02d}.tmp.mp4';fin=f'{OUT}/part{ci:02d}.mp4'
            ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p','-r',str(FPS),tmp],stdin=subprocess.PIPE)
            for f in range(s,e):
                u=await pg.evaluate(f'(render({f/FPS}),document.getElementById("c").toDataURL("image/jpeg",0.92))')
                ff.stdin.write(base64.b64decode(u.split(',',1)[1]))
            ff.stdin.close();ff.wait();assert ff.returncode==0;os.rename(tmp,fin);files.append(fin);print('part',ci,flush=True)
        await b.close()
    open(f'{OUT}/list.txt','w').write(''.join(f"file '{f}'\n" for f in files))
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',f'{OUT}/list.txt','-c','copy',f'{OUT}/video.mp4'],check=True)
    subprocess.run(['ffmpeg','-y','-v','error','-i',f'{OUT}/video.mp4','-i',(sys.argv[2] if len(sys.argv)>2 else '/home/claude/sing/nasheed_v2.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart','/home/claude/huroof/assets/nasheed_alif.mp4'],check=True)
    print('done')
asyncio.run(main())
