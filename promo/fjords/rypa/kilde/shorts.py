import json,subprocess,re,os,glob,sys
from PIL import Image,ImageOps,ImageFilter,ImageEnhance
exec(open('/tmp/ryp/script.py').read())
D='/tmp/ryp/'; O='/tmp/ryps/'
exec(open('/tmp/ryp/imgmap.py').read())
tl=json.load(open(D+'timeline.json'))['timeline']
def path(k): return M[k]
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
# --- word timings (global), same cut logic as voice.py
words=[]; segi=0
for ci,c in enumerate(CH):
    j=json.load(open(D+f'ch{ci}.json')); st=j['starts']; chars=j['chars']; s=j['s']; e=j['e']
    total=dur(D+f'ch{ci}.mp3')
    r=subprocess.run(['ffmpeg','-i',D+f'ch{ci}.mp3','-af','silencedetect=n=-38dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
    sil=list(zip([float(x) for x in re.findall(r'silence_start: ([\d.]+)',r)],[float(x) for x in re.findall(r'silence_end: ([\d.]+)',r)]))
    cuts=[0.0]
    for k in range(1,len(st)):
        pe=max([e[i] for i in range(len(chars)) if e[i]<=st[k]+1e-3 and chars[i].strip()] or [st[k]])
        c0=(pe+st[k])/2
        cand=[(a,b) for a,b in sil if b<=c0+0.35 and b>=c0-1.5]
        if cand: a,b=max(cand,key=lambda x:x[1]); c0=(a+b)/2
        cuts.append(c0)
    cuts.append(total)
    # words from chars, skipping [tags]
    intag=False; cur=''; ws=None; we=None; wl=[]
    for i,ch in enumerate(chars):
        if ch=='[': intag=True; continue
        if ch==']': intag=False; continue
        if intag: continue
        if ch.isspace():
            if cur.strip(): wl.append((ws,we,cur))
            cur=''; ws=None; continue
        if ws is None: ws=s[i]
        cur+=ch; we=e[i]
    if cur.strip(): wl.append((ws,we,cur))
    for k in range(len(c)):
        g0=tl[segi+k][1]
        for a,b,w in wl:
            if cuts[k]<=a<cuts[k+1]: words.append((g0+a-cuts[k],g0+b-cuts[k],w,segi+k))
    segi+=len(c)
json.dump(words,open(O+'words.json','w'))
print(len(words))
