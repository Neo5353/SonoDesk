from design import appearance,icon
from access import Session
from PySide6.QtCore import QPropertyAnimation,QEasingCurve
from engine import *
import desktop as desk,sys,threading,queue
from PySide6.QtCore import Qt,QTimer,QDate,QUrl,QLockFile
from PySide6.QtGui import QPixmap,QDesktopServices,QIcon,QColor
from PySide6.QtWidgets import *
from voice import transcribe
L=Qt.AlignmentFlag
def box(horizontal=False):
 w=QWidget();b=(QHBoxLayout if horizontal else QVBoxLayout)(w);b.setContentsMargins(0,0,0,0);b.setSpacing(14);return w,b
def label(s,kind=''):
 a=QLabel(s);a.setTextFormat(Qt.PlainText);a.setObjectName(kind);a.setWordWrap(True);return a
def btn(s,fn,primary=False):
 b=QPushButton(s);b.clicked.connect(lambda:fn());b.setObjectName('primary' if primary else '');return b
def pick(f):return QFileDialog.getOpenFileName(None,'SonoDesk','',f)[0]
class Padded(QStyledItemDelegate):
 def sizeHint(self,opt,index):
  from PySide6.QtCore import QSize
  return super().sizeHint(opt,index)+QSize(20,18)
 def paint(self,painter,opt,index):
  o=QStyleOptionViewItem(opt);super().paint(painter,o,index)
from history import History,mark,begin,entries
class Desk(QMainWindow,History):
 def __init__(self):
  super().__init__();self.setWindowTitle('SonoDesk   /   Review workspace');self.resize(1120,730)
  self.q=queue.Queue();self.busy=False;self.raw=None;self.path=None;self.last_review=None;self.pending=[]
  self.guard=None;self.resize(1152,752)
  def line(parent,kind='',horizontal=True,margin=0,stretch=0):
   pane,b=box(horizontal);pane.setObjectName(kind);pane.setAttribute(Qt.WA_StyledBackground);b.setContentsMargins(margin,margin,margin,margin);b.setSpacing(10);parent.addWidget(pane,stretch);return b
  def control(parent,txt,fn,key='',role=''):
   w=btn(txt,fn);w.setObjectName(role);w.setProperty('glyph',key);parent.addWidget(w);return w
  shell,outer=box(True);shell.setObjectName('shell');outer.setSpacing(0)
  sc=QScrollArea();sc.setWidgetResizable(True);sc.setFrameShape(QFrame.NoFrame);sc.setWidget(shell);self.setCentralWidget(sc)
  rail=line(outer,'rail',False,8);rail.parentWidget().setFixedWidth(52)
  self.logo=QLabel();self.logo.setToolTip('SonoDesk');self.logo.setAlignment(Qt.AlignCenter);rail.addWidget(self.logo);rail.addSpacing(20)
  self.tabs=[control(rail,'',lambda:self.page(0),'file','railbtn'),control(rail,'',lambda:self.page(1),'audit','railbtn')]
  for button in self.tabs:button.setCheckable(True)
  rail.addStretch();self.help=control(rail,'',self.tour,'help','railbtn')
  self.gear=control(rail,'',self.settings_info,'gear','railbtn')
  self.lockbtn=control(rail,'',lambda:self.guard and self.guard.lock(),'lock','railbtn')
  main=line(outer,stretch=1,horizontal=False);main.setSpacing(0)
  header=line(main,'top',True,13);self.head=label('','title');self.head.setWordWrap(False);header.addWidget(self.head);header.addStretch()
  self.local=label('','chip');self.local.setWordWrap(False);header.addWidget(self.local)
  self.mode=control(header,'',lambda:appearance(self,True))
  v=line(main,horizontal=False,margin=16,stretch=1);self.stack=QStackedWidget();v.addWidget(self.stack,1)
  page,b=box();self.stack.addWidget(page)
  row=line(b,stretch=1)
  l=line(row,'card',False,14,5);r=line(row,'card',False,14,6)
  src=line(l);self.source=label('','over');src.addWidget(self.source);src.addStretch();self.zoom_btn=control(src,'100%',self.zoom,'zoom')
  self.preview=label('','preview');self.preview.setAlignment(L.AlignCenter);self.preview.setMinimumSize(180,175);self.preview.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Ignored);self.preview.mousePressEvent=lambda e:self.zoom();l.addWidget(self.preview,1)
  self.open=control(l,'',self.select,'plus','primary');self.watch=QCheckBox();self.watch.setEnabled(desk.WIN);self.watch.setChecked(desk.WIN and C.getboolean('watch',fallback=False));l.addWidget(self.watch)
  dest=line(r);self.dest=label('','over');dest.addWidget(self.dest);dest.addStretch();self.voice=control(dest,'',self.audio,'audio')
  self.editor=QPlainTextEdit();self.editor.setMinimumWidth(220);r.addWidget(self.editor,1)
  h=line(r);h.addStretch();self.save=control(h,'',self.review,'save');self.send=control(h,'',self.sendto,'paste','primary')
  self.warning=label('','muted');r.addWidget(self.warning)
  page,b=box();self.stack.addWidget(page);b.setSpacing(12)
  totals=line(b);self.values=[];self.names=[]
  for i in range(5):
   group=line(totals,'metric',False,12,1);group.setSpacing(3)
   title=label('','muted');value=label('0','big');value.setWordWrap(False);group.addWidget(title);group.addWidget(value);self.names.append(title);self.values.append(value)
  card=line(b,'card',False,12,1);h=line(card)
  self.date=QDateEdit(QDate.currentDate());self.date.setDisplayFormat('MMMM yyyy');self.date.dateChanged.connect(self.refresh);h.addWidget(self.date)
  self.search=QLineEdit();self.search.setClearButtonEnabled(True);self.search.textChanged.connect(self.filter);h.addWidget(self.search,1)
  self.hist=control(h,'Import history',lambda:self.page(2),'clock')
  self.add=control(h,'',self.batch,'plus','primary')
  self.table=QTableWidget(0,6);self.table.setItemDelegate(Padded(self.table));self.table.setAlternatingRowColors(True);self.table.setShowGrid(False);self.table.verticalHeader().hide();self.table.setSelectionBehavior(QAbstractItemView.SelectRows);self.table.setEditTriggers(QAbstractItemView.NoEditTriggers);self.table.horizontalHeader().setDefaultAlignment(Qt.AlignLeft|Qt.AlignVCenter);self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents);self.table.horizontalHeader().setStretchLastSection(True);self.table.setTextElideMode(Qt.ElideNone);self.table.setWordWrap(False);self.table.setHorizontalScrollMode(QAbstractItemView.ScrollPerPixel);self.table.setMinimumHeight(160);card.addWidget(self.table,1)
  h=line(card);self.stats=label('','muted');h.addWidget(self.stats,1)
  control(h,'Download monthly CSV',lambda:self.download(False),'sheet');control(h,'Download summary PDF',lambda:self.download(True),'pdf')
  h=line(v);self.status=label('','muted');h.addWidget(self.status,1);h.addWidget(label(C['vision'].split('-q4')[0],'muted'))
  self.setup_log();appearance(self)
  self.translate();self.page(0);self.timer=QTimer(self);self.timer.timeout.connect(self.poll);self.timer.start(180)
  if desk.WIN:QApplication.clipboard().dataChanged.connect(self.clip)
 def settings_info(self):
  QDesktopServices.openUrl(QUrl.fromLocalFile(str(HOME/'config.ini')))
 def zoom(self):
  if not self.raw:return
  dlg=QDialog(self);dlg.setWindowTitle('SonoDesk  /  100%');dlg.resize(820,580)
  area=QScrollArea();p=QPixmap();p.loadFromData(self.raw);image=QLabel();image.setPixmap(p);image.resize(p.size());area.setWidget(image);QVBoxLayout(dlg).addWidget(area);dlg.exec()
 def resizeEvent(self,e):
  super().resizeEvent(e)
  if getattr(self,'raw',None):QTimer.singleShot(0,self.scale)
 def scale(self):
  if not self.raw:return
  p=QPixmap();p.loadFromData(self.raw);self.preview.setPixmap(p.scaled(max(1,self.preview.width()-32),max(1,self.preview.height()-32),Qt.KeepAspectRatio,Qt.SmoothTransformation))
 def lang(self):self.translate()
 def translate(self):
  self.local.setText('Offline');self.search.setPlaceholderText('Search studies')
  self.source.setText('Worksheet');self.dest.setText('Report draft')
  self.warning.setText('Verify patient, side, numbers and units before use.')
  self.watch.setText('Watch clipboard')
  for w,title in zip(self.names,['Total studies','Ultrasound','X-ray','CT','MRI']):w.setText(title)
  self.heading()
  if not self.raw:self.preview.setText('Open a PNG or JPEG\nor copy from '+C['source'])
  self.editor.setPlaceholderText('Your editable draft appears here.')
  self.status.setText('Local workspace • Test data only')
  self.table.setHorizontalHeaderLabels(HEAD);self.refresh()
 def heading(self):
  self.head.setText(['Report review','Monthly audit','Import history'][self.stack.currentIndex()])
 def page(self,i):
  self.stack.setCurrentIndex(i);self.heading()
  if self.isVisible() and not os.getenv('SONO_REDUCE_MOTION'):
   fx=QGraphicsOpacityEffect(self.stack);self.stack.setGraphicsEffect(fx);self.fade=QPropertyAnimation(fx,b'opacity',self)
   self.fade.setDuration(210);self.fade.setStartValue(.65);self.fade.setEndValue(1);self.fade.setEasingCurve(QEasingCurve.OutCubic);self.fade.start(QPropertyAnimation.DeleteWhenStopped)
  if i==2:self.showlog()
  if i==0:QTimer.singleShot(0,self.scale)
  for n,b in enumerate(self.tabs):b.setChecked(min(i,1)==n)
 def tour(self):
  self.tourstep=0;self.nextstep()
 def nextstep(self):
  i=self.tourstep
  if i==4:self.page(0);return
  self.page(int(i>=2));w=[self.open,self.save,self.add,self.table][i]
  w.setStyleSheet('border:3px solid #c47c18;')
  msg=['Open a worksheet or copy it from Voyager.','Review all values before saving or pasting.','Add text PDFs and verify filtered text.','Search and export a month. Open the clock for import history.'][i]
  ok=QMessageBox.question(self,'SonoDesk   •   '+str(i+1)+' / 4',msg,QMessageBox.Ok|QMessageBox.Cancel);w.setStyleSheet('')
  if ok==QMessageBox.Ok:self.tourstep+=1;self.nextstep()
 def error(self,e):
  if self.guard and self.guard.locked:return
  desk.cue(2);self.status.setText('!  '+(str(e)[:110] if isinstance(e,(ValueError,RuntimeError)) else type(e).__name__)+'  •  Review required');self.showNormal()
 def work(self,fn,done):
  if self.guard and self.guard.locked:return
  if self.busy:return
  self.busy=True;self.status.setText('◌   '+'Processing locally…');self.stack.setEnabled(False)
  def run():
   try:self.q.put((done,fn()))
   except Exception as e:self.q.put((self.error,e))
  threading.Thread(target=run,daemon=True).start()
 def poll(self):
  if self.guard and self.guard.locked:return
  if self.q.empty():return
  fn,result=self.q.get();self.busy=False;self.stack.setEnabled(True)
  try:fn(result)
  except Exception as e:self.error(e)
  if self.active_id is not None:self.finishfile('Failed','Local model or processing error. Check runtime and retry.')
  if self.pending:QTimer.singleShot(50,self.nextpdf)
 def clip(self):
  if self.guard and self.guard.locked:return
  token=C['source'].strip().casefold()
  if not self.watch.isChecked() or not token or token not in desk.title(desk.foreground()).casefold():return
  if self.busy or self.editor.document().isModified():return self.error(ValueError('Busy: save first and retry'))
  from PIL import ImageGrab
  try:
   a=ImageGrab.grabclipboard()
   if isinstance(a,Image.Image):return self.input(a)
   path=a[0] if isinstance(a,list) and len(a)==1 else QApplication.clipboard().text().strip('"')
   if path.lower().endswith(('.png','.jpg','.jpeg')) and len(path)>3 and path[1:3] in (':\\',':/'):self.input(Image.open(path).copy())
  except Exception as e:self.error(e)
 def select(self):
  p=pick('Images (*.png *.jpg *.jpeg)')
  if p:
   try:self.input(Image.open(p).copy())
   except Exception as e:self.error(e)
 def input(self,im):
  if self.editor.document().isModified() and QMessageBox.question(self,'Replace?','Discard unsaved changes?')!=QMessageBox.Yes:return
  desk.cue(0);self.page(0);self.work(lambda:draft(im),self.loaded)
 def loaded(self,res):
  text,self.raw,self.path=res;self.scale();self.editor.setPlainText(text);self.editor.document().setModified(False);self.status.setText('✓  '+self.path.name);self.showNormal()
 def audio(self):
  p=pick('WAV • 16 kHz mono (*.wav)')
  if p:self.work(lambda:transcribe(p),self.spoken)
 def spoken(self,text):
  self.status.setText('TinyASR • English')
  if text and QMessageBox.question(self,'Append voice note?',text)==QMessageBox.Yes:self.editor.appendPlainText(text)
 def review(self):
  text=self.editor.toPlainText().strip()
  if not text or not self.raw:return self.error(ValueError('Open a worksheet first'))
  try:self.path=archive(text,self.raw,'Reviewed');self.last_review=text;self.status.setText('✓  '+self.path.name);self.editor.document().setModified(False)
  except Exception as e:self.error(e)
 def sendto(self):
  try:
   h,t=desk.target();text=self.editor.toPlainText().strip()
   if text!=self.last_review or not text or not self.path or 'Reviewed' not in self.path.name or self.editor.document().isModified():raise ValueError('Save reviewed PDF first')
   if QMessageBox.question(self,'Confirm destination',t+'\nCorrect patient and cursor field? Clipboard will be replaced.',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:return
   if desk.target()!=(h,t) or not desk.u.SetForegroundWindow(h):raise ValueError('Target changed')
   old=self.watch.isChecked();self.watch.setChecked(False);QApplication.clipboard().setText(text);seq=desk.u.GetClipboardSequenceNumber()
   def finish():
    try:
     if self.guard and self.guard.locked:return
     desk.paste(h,t,seq);desk.cue(1);self.status.setText('Paste sent • verify in target')
    except Exception as e:self.error(e)
    finally:self.watch.setChecked(old)
   QTimer.singleShot(300,finish)
  except Exception as e:self.error(e)
 def batch(self):
  if self.pending or self.busy or self.active_id:return
  paths=QFileDialog.getOpenFileNames(self,'Audit','','PDF (*.pdf)')[0]
  if paths:
   bid=begin(paths);self.reload();self.startlog(bid,[(i,p) for i,p,_,_ in entries(bid)])
 def nextpdf(self):
  if self.guard and self.guard.locked:return
  if not self.pending:return
  item=self.pending.pop(0)
  if isinstance(item,tuple):self.active_id,item=item
  path=Path(item)
  attempt=self.active_id
  try:
   key,day,body=readcase(path)
   with db() as con:
    if con.execute('select 1 from cases where id=?',(key,)).fetchone():raise ValueError('Duplicate PDF')
   check=QMessageBox(QMessageBox.Question,'Verify stripped text','Check the text below. Are all identifiers removed?',QMessageBox.Yes|QMessageBox.No,self)
   check.setDefaultButton(QMessageBox.No)
   check.setTextFormat(Qt.PlainText)
   check.setInformativeText(body)
   if check.exec()!=QMessageBox.Yes:raise ValueError('Review deferred')
   def done(meta):
    if attempt!=self.active_id:return
    if QMessageBox.question(self,'Accept row?',day+'   |   '+' • '.join(meta))==QMessageBox.Yes:
     try:save(key,day,meta)
     except OSError:
      with db() as con:
       if not con.execute('SELECT 1 FROM cases WHERE id=?',(key,)).fetchone():raise
      self.finishfile('Added','Saved in app. Daily CSV write failed. Export manually.');self.refresh();return
     self.finishfile('Added',day+' • '+meta[0]);self.date.setDate(QDate.fromString(day,'yyyy-MM-dd'));self.refresh();self.status.setText('✓  '+day+'.csv')
    else:self.finishfile('Awaiting review','Row not approved');self.status.setText('Review deferred')
   self.work(lambda:extract(body),done)
  except Exception as e:
   reason=str(e)
   if reason=='Duplicate PDF':self.finishfile('Duplicate','Identical PDF already accepted')
   elif reason in ('Review deferred','Possible identifier'):self.finishfile('Awaiting review',reason)
   else:self.finishfile('Failed',reason if isinstance(e,ValueError) and reason in ('Unknown layout or scanned PDF','Missing study date','Draft: use reviewed copy','Long report: manual review') else 'File unavailable or unreadable')
   if attempt is None:self.error(e)
   if self.pending:QTimer.singleShot(100,self.nextpdf)
 def refresh(self):
  self.month=self.date.date().toString('yyyy-MM');data=rows(self.month);self.table.setRowCount(len(data))
  for i,row in enumerate(data):
   for j,v in enumerate(row):
    item=QTableWidgetItem(v);self.table.setItem(i,j,item)
    if j==5:item.setForeground(QColor(self.colors['accent' if v=='Complete' else 'warn']))
    if j==1:item.setForeground(QColor(self.colors['accent']))
  self.table.resizeRowsToContents()
  for w,value in zip(self.values,[len(data)]+[sum(r[1]==m for r in data) for m in MOD[:4]]):w.setText(str(value))
  self.filter()
 def filter(self):
  term=self.search.text().casefold().strip();n=0
  for i in range(self.table.rowCount()):
   show=any(term in self.table.item(i,j).text().casefold() for j in range(6));self.table.setRowHidden(i,not show);n+=int(show)
  self.stats.setText(f'{n} / {self.table.rowCount()}  '+'shown   •   Export full month')
 def download(self,is_pdf):
  name=QFileDialog.getSaveFileName(self,'Save','Audit-'+self.month+('.pdf' if is_pdf else '.csv'))[0]
  if name:
   try:summary(name,self.month) if is_pdf else export(name,rows(self.month));self.status.setText('✓  '+name)
   except Exception as e:self.error(e)
if __name__=='__main__':
 a=QApplication(sys.argv);lock=QLockFile(str(HOME/'app.lock'))
 if not lock.tryLock(100):(HOME/'open.request').touch();sys.exit(0)
 proc=None
 def create():
  global proc
  proc=desk.runtime();return Desk()
 session=Session(create)
 if '--silent' not in sys.argv:session.reveal()
 a.exec()
 if proc:proc.terminate()
