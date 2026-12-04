import os
import json, sys
from faster_whisper import WhisperModel
S=os.environ.get('MV_DIR', '/tmp/mv')
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4)
# lyrics as a decoding hint, read from the private lyrics.json (not in the repo)
prompt=' '.join(l['th'] for l in json.load(open(S+'/lyrics.json'))['lyrics']) if os.path.exists(S+'/lyrics.json') else None
import soundfile as sf; a,_=sf.read(S+'/src/seg.wav',dtype='float32')
segs,info=m.transcribe(a,language='th',word_timestamps=True,initial_prompt=prompt,vad_filter=False,beam_size=5)
out=[]
for s in segs:
    out.append({'start':s.start+95,'end':s.end+95,'text':s.text,'words':[{'s':w.start+95,'e':w.end+95,'w':w.word} for w in s.words]})
    print(f"{s.start+95:7.2f}-{s.end+95:7.2f} {s.text}",flush=True)
json.dump(out,open(S+'/src/whisper.json','w'),ensure_ascii=False,indent=1)
