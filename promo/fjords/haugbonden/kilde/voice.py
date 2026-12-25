import json,subprocess
exec(open('/tmp/hau/script.py').read())
D='/tmp/hau/'
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
SR=44100
parts=[]  # (file or ('sil',sec))
timeline=[] # (key, start_time)
t=3.0; parts.append(('sil',3.0))
segi=0; SEGS=[]
for ci,c in enumerate(CH):
    j=json.load(open(D+f'ch{ci}.json'))
    st=j['starts']; chars=j['chars']; s=j['s']; e=j['e']; full=''.join(chars)
    total=dur(D+f'ch{ci}.mp3')
    # cut points
    r=subprocess.run(['ffmpeg','-i',D+f'ch{ci}.mp3','-af','silencedetect=n=-38dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
    import re
    sil=list(zip([float(x) for x in re.findall(r'silence_start: ([\d.]+)',r)],[float(x) for x in re.findall(r'silence_end: ([\d.]+)',r)]))
    cuts=[0.0]
    for k in range(1,len(st)):
        # last non-space char ending before st[k]
        pe=max([e[i] for i in range(len(chars)) if e[i]<=st[k]+1e-3 and chars[i].strip()] or [st[k]])
        c0=(pe+st[k])/2
        cand=[(a,b) for a,b in sil if b<=c0+0.35 and b>=c0-1.5]
        if cand:
            a,b=max(cand,key=lambda x:x[1]); c0=(a+b)/2
        else: print('NO SILENCE',ci,k)
        cuts.append(c0)
    cuts.append(total)
    for k,(key,txt) in enumerate(c):
        a,b=cuts[k],cuts[k+1]
        f=D+f'seg/s{segi:02d}.wav'
        subprocess.run(['ffmpeg','-y','-v','error','-ss',f'{a:.3f}','-t',f'{b-a:.3f}','-i',D+f'ch{ci}.mp3','-af',f'afade=t=in:d=0.01,afade=t=out:st={max(0,b-a-0.02):.3f}:d=0.02','-ar',str(SR),'-ac','1',f])
        timeline.append((key,t)); SEGS.append((key,t,a,b,ci))
        d=dur(f); parts.append(f); t+=d
        if key=='g04':
            parts+= [('sil',0.5),D+'fx.wav',('sil',0.3)]; t+=0.5+dur(D+'fx.wav')+0.3
        last = (k==len(c)-1)
        p = 4.5 if last else 1.0
        if key=='end': p=6.0
        parts.append(('sil',p)); t+=p
        segi+=1
# build concat
lst=[]
for i,p in enumerate(parts):
    if isinstance(p,tuple):
        f=D+f'seg/sil{i}.wav'; subprocess.run(['ffmpeg','-y','-v','error','-f','lavfi','-i',f'anullsrc=r={SR}:cl=mono','-t',f'{p[1]:.3f}',f]); p=f
    lst.append(f"file '{p}'")
open(D+'list.txt','w').write('\n'.join(lst))
subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',D+'list.txt','-c:a','pcm_s16le',D+'voice.wav'])
json.dump({'timeline':timeline,'total':t,'segs':SEGS},open(D+'timeline.json','w'))
print(round(t,1),len(timeline))
