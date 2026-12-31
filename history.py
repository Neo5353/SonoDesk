from engine import db,dt,Path
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt,QTimer
STATES=['Selected','Added','Duplicate','Awaiting review','Failed','Queued']
def init_log():
 with db() as con:
  con.executescript("""CREATE TABLE IF NOT EXISTS imports(id INTEGER PRIMARY KEY,stamp TEXT NOT NULL);
 CREATE TABLE IF NOT EXISTS entries(id INTEGER PRIMARY KEY,batch INTEGER,path TEXT,state TEXT,reason TEXT);
 CREATE INDEX IF NOT EXISTS by_import ON entries(batch);
 UPDATE entries SET state='Failed',reason='Interrupted. Retry to reconcile.' WHERE state='Queued';""")
def begin(paths):
 with db() as con:
  bid=con.execute('INSERT INTO imports(stamp) VALUES(?)',(dt.datetime.now().strftime('%Y-%m-%d   %H:%M:%S'),)).lastrowid
  con.executemany("INSERT INTO entries(batch,path,state,reason) VALUES(?,?,'Queued','Waiting')",[(bid,str(p)) for p in paths])
 return bid
def entries(bid):
 with db() as con:return con.execute('SELECT id,path,state,reason FROM entries WHERE batch=? ORDER BY id',(bid,)).fetchall()
def mark(idx,status,why):
 with db() as con:con.execute('UPDATE entries SET state=?,reason=? WHERE id=?',(status,why,idx))
class History:
 def setup_log(self):
  init_log();self.active_id=None;self.import_id=None
  page=QWidget();lay=QVBoxLayout(page);lay.setContentsMargins(0,0,0,0);self.stack.addWidget(page)
  top=QHBoxLayout();lay.addLayout(top)
  def action(parent,glyph,tip,fn):
   b=QPushButton();b.setProperty('glyph',glyph);b.setProperty('tip',tip);b.clicked.connect(lambda:fn());parent.addWidget(b);return b
  action(top,'back','Return to monthly audit',lambda:self.page(1))
  self.batches=QComboBox();self.batches.setMinimumWidth(210);top.addWidget(self.batches);top.addStretch()
  self.retry=action(top,'retry','Retry failed files only',lambda:self.resume('Failed'))
  self.resume_btn=action(top,'review','Review deferred files',lambda:self.resume('Awaiting review'))
  self.summary_tiles=[];line=QHBoxLayout();lay.addLayout(line);self.selection='Selected'
  for name,key in zip(STATES,['audit','yes','duplicate','review','retry','clock']):
   pane=QWidget();pane.setObjectName('metric');pane.setAttribute(Qt.WA_StyledBackground);line.addWidget(pane,1)
   col=QVBoxLayout(pane);col.setSpacing(3);h=QHBoxLayout();col.addLayout(h)
   act=lambda n=name:self.showlog(n)
   val=QLabel('0');val.setObjectName('big');h.addWidget(val);h.addStretch()
   b=action(h,key,'Show '+name.lower()+' files',act);b.setCheckable(True)
   title=QLabel(name);title.setObjectName('muted');col.addWidget(title)
   for w in (pane,val,title):
    w.setCursor(Qt.PointingHandCursor);w.mousePressEvent=lambda e,go=act:go()
   self.summary_tiles.append((val,b))
  self.log=QTableWidget(0,3);self.log.setHorizontalHeaderLabels(['File','Outcome','Details']);self.log.verticalHeader().hide()
  self.log.setAlternatingRowColors(True);self.log.setShowGrid(False);self.log.setEditTriggers(QAbstractItemView.NoEditTriggers)
  self.log.setSelectionBehavior(QAbstractItemView.SelectRows);hdr=self.log.horizontalHeader();hdr.setDefaultAlignment(Qt.AlignLeft|Qt.AlignVCenter)
  hdr.setSectionResizeMode(QHeaderView.ResizeToContents);hdr.setStretchLastSection(True);lay.addWidget(self.log,1)
  self.lognote=QLabel();self.lognote.setWordWrap(True);self.lognote.setObjectName('muted');lay.addWidget(self.lognote)
  self.batches.currentIndexChanged.connect(lambda:self.showlog('Selected'))
  self.reload()
 def reload(self):
  self.batches.blockSignals(True);self.batches.clear()
  with db() as con:
   for bid,stamp in con.execute('SELECT id,stamp FROM imports ORDER BY id DESC'):self.batches.addItem(f'Batch {bid}    ·    {stamp}',bid)
  self.batches.blockSignals(False);self.showlog('Selected')
 def showlog(self,status=None):
  if status:self.selection=status
  allrows=entries(self.batches.currentData())
  for name,(val,b) in zip(STATES,self.summary_tiles):
   count=len(allrows) if name=='Selected' else sum(r[2]==name for r in allrows)
   val.setText(str(count));b.setChecked(self.selection==name)
   if name=='Failed':self.retry.setEnabled(count>0)
   if name=='Awaiting review':self.resume_btn.setEnabled(count>0)
  records=[r for r in allrows if self.selection in ('Selected',r[2])]
  self.log.setRowCount(len(records))
  for i,(_,path,state,reason) in enumerate(records):
   for j,v in enumerate((Path(path).name,state,reason)):
    item=QTableWidgetItem(v);item.setToolTip(path if j==0 else v);self.log.setItem(i,j,item)
  self.lognote.setText(f'{len(records)} of {len(allrows)} files shown   •   Only accepted studies count toward monthly totals.' if allrows else 'No imports yet. Select PDFs in Monthly audit to get started.')
 def resume(self,status):
  bid=self.batches.currentData();items=[(i,p) for i,p,s,_ in entries(bid) if s==status]
  if not items or self.busy or self.pending:return
  for i,p in items:mark(i,'Queued','Waiting for retry')
  self.startlog(bid,items)
 def startlog(self,bid,items):
  self.import_id=bid;self.pending=list(items);self.showlog('Selected');self.page(2);self.nextpdf()
 def finishfile(self,state,reason):
  if self.active_id is not None:
   mark(self.active_id,state,reason);self.active_id=None;self.showlog()
   if not self.pending:
    self.status.setText('Import complete   •   Check import history');self.import_id=None
   else:self.status.setText(f'{len(self.pending)} files remaining')
 def interrupt(self):
  for item in self.pending:
   if isinstance(item,tuple):mark(item[0],'Awaiting review','Paused on lock')
  self.pending.clear()
  if self.active_id is not None:self.finishfile('Awaiting review','Interrupted on lock')
  self.showlog()
