import requests,sys
from concurrent.futures import ThreadPoolExecutor
P=[('music1.mp3', 'Tender, lonely instrumental Nordic medieval music for a documentary: solo wooden flute, soft nyckelharpa, warm low strings, wide empty mountain valley, sorrow and wonder, slowly growing hope, no vocals'), ('music2.mp3', 'Warm hopeful instrumental Norwegian folk music: hardanger fiddle, langeleik and gentle strings, coming home to a green valley, soft and emotional, ends calm, no vocals')]
S=[('amb.mp3', 'Quiet mountain valley in Norway, light wind in birch trees, distant stream, a few birds, no voices', 22), ('fx.mp3', 'A small herd of cows with old cowbells walking slowly closer in a quiet mountain valley, no voices', 6)]
def a(x):
  r=requests.post("https://api.elevenlabs.io/v1/music",headers={"xi-api-key":"dummy"},json={"prompt":x[1],"music_length_ms":240000},timeout=600); open(x[0],"wb").write(r.content) if r.ok else 0; return x[0],r.status_code,'' if r.ok else r.text[:200]
def b(x):
  r=requests.post("https://api.elevenlabs.io/v1/sound-generation",headers={"xi-api-key":"dummy"},json={"text":x[1],"duration_seconds":x[2]},timeout=300); open(x[0],"wb").write(r.content) if r.ok else 0; return x[0],r.status_code,'' if r.ok else r.text[:200]
with ThreadPoolExecutor(4) as e:
  for r in [e.submit(a,x) for x in P]+[e.submit(b,x) for x in S]: print(*r.result(),flush=True)
