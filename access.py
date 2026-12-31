from design import appearance
import hashlib,hmac,secrets,json,os,time,math
from pathlib import Path
from PySide6.QtCore import Qt,QTimer,QEvent,QObject,QPointF
from PySide6.QtWidgets import *
from PySide6.QtGui import QPainter,QColor,QPen
from engine import HOME,C
class Account:
 def __init__(self,base=HOME):self.file=base/'access.json'
 def read(self):return json.loads(self.file.read_text())
 def write(self,data):
  temp=self.file.with_suffix('.tmp')
  temp.write_text(json.dumps(data));os.chmod(temp,0o600);temp.replace(self.file)
 def derive(self,p,s):return hashlib.pbkdf2_hmac('sha256',p.encode(),bytes.fromhex(s),600000).hex()
 def create(self,p,confirm):
  if self.file.exists():raise ValueError('Already set up')
  if len(p.strip())<12 or p!=confirm:raise ValueError('Use 12+ characters and match both entries.')
  s=secrets.token_hex(24);self.write(dict(salt=s,digest=self.derive(p,s),fails=0,until=0))
 def verify(self,p):
  data=self.read()
  if time.time()<data['until']:raise ValueError('Locked. Try again in %ds.'%math.ceil(data['until']-time.time()))
  ok=hmac.compare_digest(self.derive(p,data['salt']),data['digest'])
  data['fails']=0 if ok else data['fails']+1
  data['until']=time.time()+min(300,30*2**min(4,data['fails']-5)) if data['fails']>=5 else 0
  self.write(data)
  if not ok:raise ValueError('Incorrect password. Please retry.')
class Orbit(QWidget):
 def __init__(self):
  super().__init__();self.setMinimumSize(230,230);self.phase=0
  self.clock=QTimer(self);self.clock.timeout.connect(self.frame)
 def frame(self):self.phase+=.023;self.update()
 def showEvent(self,e):
  if not os.getenv('SONO_REDUCE_MOTION'):self.clock.start(40)
 def hideEvent(self,e):self.clock.stop()
 def paintEvent(self,e):
  p=QPainter(self);p.setRenderHint(QPainter.Antialiasing);p.translate(self.width()/2,self.height()/2)
  r=min(self.width(),self.height())*.44;p.scale(r/120,r/120)
  for i in range(120):
   p.save();p.rotate(i*3);p.setPen(QPen(QColor(self.window().colors['soft']),1));p.drawLine(0,112,0,116 if i%5 else 120);p.restore()
  for i,c in enumerate(['#66e5ce','#ffc686','#a7b3ff','#ff897c']):
   p.setPen(QPen(QColor(c),3));p.drawArc(-104,-104,208,208,int((90*i+10+self.phase*16)*16),1120)
  for i in range(-36,37):
   x=i*2.25;v=3+math.exp(-(x/49)**2)*(22+19*math.sin(x*.12+self.phase*2)+12*math.cos(x*.25-self.phase))
   p.setPen(QPen(QColor(self.window().colors['accent']),1.45));p.drawLine(QPointF(x,-v),QPointF(x,v))
class Gate(QWidget):
 def __init__(self,account,unlock):
  super().__init__();self.account=account;self.unlock=unlock;self.setup=not account.file.exists();self.setWindowTitle('SonoDesk   /   Local access')
  self.setObjectName('gate')
  self.resize(820,470);layout=QHBoxLayout(self);layout.setContentsMargins(36,36,48,36);layout.setSpacing(45);layout.addWidget(Orbit(),1)
  form=QVBoxLayout();form.setSpacing(14);layout.addLayout(form,1);form.addStretch()
  def add(text,style=''):
   a=QLabel(text);a.setObjectName(style);a.setWordWrap(True);form.addWidget(a);return a
  controls=QHBoxLayout();controls.addStretch();self.mode=QPushButton();self.mode.clicked.connect(lambda:appearance(self,True));controls.addWidget(self.mode);form.addLayout(controls);tag=add('SONODESK     /     LOCAL ACCESS','tag');heading=add('','title')
  subtitle=add('Choose at least 12 characters.' if self.setup else 'Enter your workspace password.')
  self.entry=QLineEdit();self.confirm=QLineEdit()
  for w,s in [(self.entry,'Password'),(self.confirm,'Confirm password')]:
   w.setEchoMode(QLineEdit.Password);w.setPlaceholderText(s);w.setAccessibleName(s);form.addWidget(w)
  self.confirm.setVisible(self.setup)
  b=QPushButton('Create & unlock' if self.setup else 'Unlock workspace   →');b.setObjectName('primary');b.clicked.connect(self.go);form.addWidget(b)
  self.entry.returnPressed.connect(self.confirm.setFocus if self.setup else self.go);self.confirm.returnPressed.connect(self.go)
  self.note=add('Offline   ·   Local device only');form.addStretch()
  b.setProperty('glyph','unlock');b.setProperty('tip','Create password and unlock' if self.setup else 'Unlock workspace')
  appearance(self);self.entry.setFocus()
 def go(self):
  try:
   if self.setup:self.account.create(self.entry.text(),self.confirm.text())
   else:self.account.verify(self.entry.text())
  except ValueError as e:self.note.setText(str(e));return
  except Exception:self.note.setText('Cannot read local access record.');return
  finally:self.entry.clear();self.confirm.clear()
  self.hide();self.unlock()
class Session(QObject):
 def __init__(self,make):
  super().__init__();self.make=make;self.window=None;self.locked=True;self.account=Account();self.last=time.monotonic()
  self.timer=QTimer(self);self.timer.timeout.connect(self.check);self.timer.start(500)
  self.gate=Gate(self.account,self.open);QApplication.instance().installEventFilter(self)
  self.tray=QSystemTrayIcon(QApplication.style().standardIcon(QStyle.SP_ComputerIcon),self)
  self.tray.setToolTip('SonoDesk');self.tray.activated.connect(lambda *_:self.reveal());self.tray.show()
 def eventFilter(self,obj,e):
  if self.locked and self.window is not None and obj is self.window and e.type()==QEvent.Show:self.window.hide();return True
  if e.type() in (QEvent.KeyPress,QEvent.MouseButtonPress,QEvent.MouseMove,QEvent.Wheel):self.last=time.monotonic()
  return False
 def reveal(self):
  w=self.gate if self.locked else self.window;w.showNormal();w.raise_();w.activateWindow()
 def open(self):
  if self.window is None:
   self.window=self.make();self.window.guard=self
  self.locked=False;self.last=time.monotonic();self.window.translate();appearance(self.window);self.window.timer.start();self.reveal()
 def check(self):
  flag=HOME/'open.request'
  if flag.exists():flag.unlink(missing_ok=True);self.reveal()
  if not self.locked and time.monotonic()-self.last>=300:self.lock()
 def lock(self):
  if self.locked:return
  self.locked=True;w=self.window;w.timer.stop();w.interrupt()
  for dialog in QApplication.topLevelWidgets():
   if isinstance(dialog,QDialog) and dialog.isVisible():dialog.reject()
  w.hide();old=self.gate;self.gate=Gate(self.account,self.open);self.gate.show();old.deleteLater()
