import gzip,json,time,wave,array
from pathlib import Path
import wasmtime as w
def transcribe(file):
 with wave.open(str(file)) as f:
  if (f.getnchannels(),f.getsampwidth(),f.getframerate())!=(1,2,16000) or f.getnframes()>16000*120:raise ValueError('Use mono 16 kHz 16-bit WAV under 2 minutes')
  pcm=array.array('f',(x/32768 for x in array.array('h',f.readframes(f.getnframes()))))
 root=Path(__file__).resolve().parent
 st=w.Store();mod=w.Module.from_file(st.engine,str(root/'tinyasr.wasm'))
 x=w.Instance(st,mod,[w.Func(st,i.type,time.monotonic) for i in mod.imports]).exports(st)
 def call(k,*a):return x['tinyasr_'+k](st,*a)
 mem=x['memory']
 def put(b):
  p=call('alloc',len(b));mem.write(st,b,p);return p,len(b)
 def string(p):return bytes(mem.read(st,p,p+65536)).split(b'\0')[0].decode()
 err=put(bytes(512))
 def load(name):return put(gzip.decompress((root/name).read_bytes()))
 m=call('load',*load('en-ru-uk.tzf.gz'),*load('silero_vad.onnx.gz'),*err)
 if not m:raise ValueError(string(err[0]))
 f=call('file_new',m,put(b'en\0')[0],1,*err)
 if not f:raise ValueError(string(err[0]))
 words=[]
 def drain():
  while (p:=call('file_next',f)):words.extend(v['text'] for v in json.loads(string(p)))
 for j in range(0,len(pcm),80000):
  part=pcm[j:j+80000];p,n=put(part.tobytes());call('file_push',f,p,len(part));call('dealloc',p,n);drain()
 call('file_finish',f);drain();return ' '.join(words).strip()
