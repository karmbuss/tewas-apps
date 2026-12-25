import requests,sys
from concurrent.futures import ThreadPoolExecutor
P=[('music1.mp3', 'Playful mysterious instrumental Norwegian folk music for a documentary: plucked langeleik, soft pizzicato strings, low clarinet, small curious steps under the floor, a little humour, no vocals'), ('music2.mp3', 'Magical instrumental Nordic wedding procession music in the distance: hardanger fiddle, soft drum, warm strings, dreamy forest at dusk, ends calm and friendly, no vocals')]
S=[('amb.mp3', 'Quiet Norwegian farm at night, light rain, soft wind, distant cow, crackling fire, no voices', 22), ('fx.mp3', 'Three polite slow knocks on a heavy old wooden door, then the door creaks open, night, no voices', 6)]
def a(x):
  r=requests.post("https://api.elevenlabs.io/v1/music",headers={"xi-api-key":"dummy"},json={"prompt":x[1],"music_length_ms":240000},timeout=600); open(x[0],"wb").write(r.content) if r.ok else 0; return x[0],r.status_code,'' if r.ok else r.text[:200]
def b(x):
  r=requests.post("https://api.elevenlabs.io/v1/sound-generation",headers={"xi-api-key":"dummy"},json={"text":x[1],"duration_seconds":x[2]},timeout=300); open(x[0],"wb").write(r.content) if r.ok else 0; return x[0],r.status_code,'' if r.ok else r.text[:200]
with ThreadPoolExecutor(4) as e:
  for r in [e.submit(a,x) for x in P]+[e.submit(b,x) for x in S]: print(*r.result(),flush=True)
