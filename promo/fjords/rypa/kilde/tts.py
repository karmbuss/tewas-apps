import json,subprocess,base64,re,sys
exec(open('/tmp/ryp/script.py').read())
SUB={'Jostedalsrypa': 'Yoos-teh-dahls-ree-pah', 'Jostedal': 'Yoos-teh-dahl', 'Brevsteinen': 'Brehv-stay-nen', 'Bjørkehaug': 'Byur-keh-howg', 'vetle rjupa': 'vet-leh ryoo-pah', 'Rjupa': 'Ryoo-pah', 'Rypeslekta': 'Ree-peh-slek-tah', 'Rypa': 'Ree-pah'}
def enc(x):
    for i,(a,b) in enumerate(SUB.items()): x=x.replace(a,f'\x01{i}\x02')
    for i,(a,b) in enumerate(SUB.items()): x=x.replace(f'\x01{i}\x02',b)
    return x
out=[]
for ci,c in enumerate(CH):
    if len(sys.argv)>1 and str(ci) not in sys.argv[1:]: continue
    text=" ".join(t for k,t in c)
    body={"text":enc(text),"model_id":"eleven_v3","voice_settings":{"stability":0.0}}
    r=subprocess.run(['curl','-s','-X','POST','https://api.elevenlabs.io/v1/text-to-speech/J9kw7KEePRDAxDpcqjSO/with-timestamps?output_format=mp3_44100_128','-H','xi-api-key: dummy','-H','Content-Type: application/json','-d',json.dumps(body)],capture_output=True,text=True)
    d=json.loads(r.stdout)
    if 'audio_base64' not in d: print(ci,r.stdout[:300]); continue
    open(f'/tmp/ryp/ch{ci}.mp3','wb').write(base64.b64decode(d['audio_base64']))
    al=d.get('normalized_alignment') or d['alignment']
    C,A,B=al['characters'],al['character_start_times_seconds'],al['character_end_times_seconds']
    toks=[]; import re as _r
    pat='|'.join(_r.escape(a) for a in sorted(SUB,key=len,reverse=True)); pos=0
    for w in _r.findall(pat,text):
        z=SUB[w]; j=''.join(C).find(z,pos); assert j>=0,(w,z,''.join(C)[:200])
        a0,b0=A[j],B[j+len(z)-1]; n=len(w); C[j:j+len(z)]=list(w); A[j:j+len(z)]=[a0+(b0-a0)*q/n for q in range(n)]; B[j:j+len(z)]=[a0+(b0-a0)*(q+1)/n for q in range(n)]; pos=j+n
    full=''.join(al['characters']); st=al['character_start_times_seconds']
    starts=[];pos=0
    for k,t in c:
        key=re.sub(r'\[[^\]]*\]\s*','',t).strip()[:18]
        i=full.find(key,pos)
        if i<0: i=full.find(key[:7],pos)
        starts.append(st[i] if i>=0 else None); pos=max(pos,i+1)
    json.dump({'starts':starts,'end':al['character_end_times_seconds'][-1],'chars':al['characters'],'s':st,'e':al['character_end_times_seconds']},open(f'/tmp/ryp/ch{ci}.json','w'))
    print(ci,[round(x,1) if x is not None else None for x in starts],round(al['character_end_times_seconds'][-1],1))
