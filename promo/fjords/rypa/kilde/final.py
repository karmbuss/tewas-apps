import json,subprocess
D='/tmp/ryp/'
b=json.load(open(D+'b.json')); T=b[-1]; n=len(b)-1; X=0.8
inputs=[];fil=[]
for i in range(n): inputs+=['-i',D+f'clips/{i:02d}.mp4']
prev='0:v'
for i in range(1,n):
    fil.append(f"[{prev}][{i}:v]xfade=transition=fade:duration={X}:offset={b[i]-X/2:.3f}[x{i}]"); prev=f'x{i}'
fil.append(f"[{prev}]fade=t=in:st=0:d=1.5,fade=t=out:st={T-2}:d=2,format=yuv420p[vout]")
inputs+=['-i',D+'voice.wav','-i',D+'music1.mp3','-i',D+'music2.mp3','-stream_loop','-1','-i','/tmp/ryp/amb.mp3']
v,m1,m2,am=n,n+1,n+2,n+3
fil+=[f"[{v}:a]aresample=44100,apad[va0]","[va0]asplit[va2][vsc]",
 f"[{m1}:a][{m2}:a]acrossfade=d=6[mm]",
 f"[mm]atrim=0:{T},volume=0.2,afade=t=in:d=3,afade=t=out:st={T-6}:d=6,apad[ma]",
 f"[{am}:a]atrim=0:{T},volume=0.18,afade=t=in:d=2,afade=t=out:st={T-3}:d=3[aa]",
 "[ma][vsc]sidechaincompress=threshold=0.04:ratio=5:attack=20:release=600[mduck]",
 "[va2][mduck][aa]amix=inputs=3:normalize=0:duration=shortest,alimiter=limit=0.95[aout]"]
cmd=['ffmpeg','-y','-v','error',*inputs,'-filter_complex',';'.join(fil),'-map','[vout]','-map','[aout]','-c:v','libx264','-preset','medium','-crf','21','-pix_fmt','yuv420p','-profile:v','high','-level','4.1','-c:a','aac','-b:a','160k','-t',f'{T:.2f}','-movflags','+faststart',D+'out.mp4']
r=subprocess.run(cmd,capture_output=True,text=True); print(r.stderr[-800:])
