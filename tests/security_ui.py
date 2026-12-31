import os,tempfile,time,secrets
tmp=tempfile.TemporaryDirectory()
os.environ.update(QT_QPA_PLATFORM='offscreen',SONO_HOME=tmp.name,SONO_REDUCE_MOTION='1')
from app import *
from access import Account
from PySide6.QtTest import QTest
a=QApplication([]);s=Session(Desk);s.reveal()
def shot(w,name):
 QTest.qWait(75);w.grab().save('build/'+name+'.png')
shot(s.gate,'signup')
assert s.locked and s.window is None
g=s.gate;g.entry.setText('short');g.go();assert s.locked
password=secrets.token_hex(12)
g.entry.setText(password);g.confirm.setText(password);g.go()
assert not s.locked and password not in s.account.file.read_text()
w=s.window;w.lockbtn.click();s.reveal();shot(s.gate,'login')
assert s.locked and not w.isVisible() and not w.timer.isActive()
s.gate.entry.setText('wrong');s.gate.go();assert s.locked
s.gate.entry.setText(password);s.gate.go();assert not s.locked
QTimer.singleShot(80,s.lock)
QMessageBox.question(w,'Verify','Dummy report')
w.error(ValueError('Skipped'))
assert s.locked and not w.isVisible()
s.gate.entry.setText(password);s.gate.go()
s.last=time.monotonic()-302;s.check();assert s.locked
for _ in range(5):
 try:s.account.verify('wrong')
 except ValueError:pass
try:s.account.verify(password);raise AssertionError
except ValueError as e:assert 'Locked' in str(e)
print('Login, idle lock, manual lock, reveal, throttling PASS')
for i in range(3):
 save(str(i),'2026-12-23',['USG','Right renal and upper abdominal ultrasound study '+str(i),'Yes','No','Check'])
# isolated UI preview
v=Desk();v.date.setDate(QDate(2026,12,1));v.show()
for es in (False,True):
 v.spanish=es;v.translate()
 for i in (0,1):
  v.page(i)
  for width,height in [(820,540),(1024,640),(1366,768)]:
   v.resize(width,height);QTest.qWait(80)
   for b in v.findChildren(QPushButton):
    if b.isVisible():assert b.width()>=b.fontMetrics().horizontalAdvance(b.text())+8,(b.text(),b.width())
   if i:assert v.table.columnWidth(2)>v.table.fontMetrics().horizontalAdvance(v.table.item(0,2).text())
   if width==1024:shot(v,'spanish'+str(i) if es else 'english'+str(i))
print('12 layout checks PASS')
