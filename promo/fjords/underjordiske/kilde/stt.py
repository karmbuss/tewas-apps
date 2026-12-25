import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
def f(i):
    r=subprocess.run(['curl','-s','-X','POST','https://api.elevenlabs.io/v1/speech-to-text','-H','xi-api-key: dummy','-F','model_id=scribe_v1','-F','language_code=eng','-F',f'file=@/tmp/und/ch{i}.mp3'],capture_output=True,text=True).stdout
    return i,json.loads(r).get('text',r[:200])
with ThreadPoolExecutor(6) as e:
    for i,t in e.map(f,range(6)): print(i,t)
