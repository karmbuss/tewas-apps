import subprocess,json
D='/tmp/und/'; T=json.load(open(D+'b.json'))[-1]
f=["[1:a]aresample=44100,apad[va0]","[va0]asplit[va2][vsc]","[2:a]atrim=0:222[m1];[m1][3:a]acrossfade=d=7[mm]",f"[mm]atrim=0:{T},volume=0.2,afade=t=in:d=1.2,afade=t=out:st={T-6}:d=6,apad[ma]",
f"[4:a]atrim=0:{T},volume=0.32,afade=t=in:d=0.6,afade=t=out:st={T-3}:d=3[aa]","[ma][vsc]sidechaincompress=threshold=0.04:ratio=5:attack=20:release=600[mduck]","[va2][mduck][aa]amix=inputs=3:normalize=0:duration=shortest,alimiter=limit=0.95[aout]"]
r=subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-i','out.mp4','-i','voice.wav','-i','music1.mp3','-i','music2.mp3','-stream_loop','-1','-i','amb.mp3','-filter_complex',';'.join(f),'-map','0:v','-map','[aout]','-c:v','copy','-c:a','aac','-b:a','160k','-t',f'{T:.2f}','-movflags','+faststart','out2.mp4'],capture_output=True,text=True); print(r.stderr[-300:])
