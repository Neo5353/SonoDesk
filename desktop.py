import sys,ctypes,subprocess,os,time,socket
from engine import *
WIN=sys.platform=='win32'
if WIN:
 from ctypes import wintypes
 u=ctypes.windll.user32
 u.GetForegroundWindow.restype=wintypes.HWND
 u.GetWindowTextW.argtypes=[wintypes.HWND,wintypes.LPWSTR,ctypes.c_int]
 u.SetForegroundWindow.argtypes=[wintypes.HWND]
 u.GetClipboardSequenceNumber.restype=ctypes.c_uint
def title(h):
 b=ctypes.create_unicode_buffer(1024);u.GetWindowTextW(h,b,1024);return b.value
def foreground():
 return u.GetForegroundWindow() if WIN else 0
def target():
 if not WIN:raise ValueError('Windows only')
 hits=[];token=C['target'].strip().casefold()
 @ctypes.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)
 def check(h,_):
  if token and u.IsWindowVisible(ctypes.c_void_p(h)) and token in title(h).casefold():hits.append((h,title(h)))
  return True
 u.EnumWindows(check,0)
 if len(hits)!=1:raise ValueError('Open exactly one target window')
 return hits[0]
def paste(h,t,seq):
 if foreground()!=h or title(h)!=t or u.GetClipboardSequenceNumber()!=seq:raise ValueError('Window or clipboard changed')
 if any(u.GetAsyncKeyState(k)&0x8000 for k in [16,17,18,91,92]):raise ValueError('Release modifier keys')
 for key,flag in [(17,0),(86,0),(86,2),(17,2)]:u.keybd_event(key,0,flag,0)
def cue(n):
 if WIN:
  import winsound
  winsound.Beep([610,890,290][n],105)
def runtime():
 if not WIN:return
 exe=ROOT/'runtime'/'ollama.exe'
 if exe.exists():
  env=dict(os.environ,OLLAMA_NO_CLOUD='1',OLLAMA_HOST='127.0.0.1:'+str(PORT),OLLAMA_MAX_LOADED_MODELS='1',OLLAMA_MODELS=str(ROOT/'models'))
  return subprocess.Popen([str(exe),'serve'],env=env,creationflags=subprocess.CREATE_NO_WINDOW,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
