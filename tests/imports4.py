import tempfile,os,time
tmp=tempfile.TemporaryDirectory()
os.environ.update(SONO_HOME=tmp.name,QT_QPA_PLATFORM='offscreen',SONO_REDUCE_MOTION='1')
from app import *
import app
from PySide6.QtTest import QTest
a=QApplication([]);w=Desk();w.show()
def wait():
 deadline=time.monotonic()+12
 while w.pending or w.busy or w.active_id:
  QTest.qWait(12)
  assert time.monotonic()<deadline
 QTest.qWait(100)
def shot(name):
 QTest.qWait(100)
 if os.getenv('QT_SCALE_FACTOR','1')=='1':w.grab().save('build/'+name+'.png')
def make(n):
 f=HOME/f'Study-{n:02}.pdf';doc=pdf();doc.multi_cell(0,7,f'MRN: 87234812\nDate: 2026-12-0{n}\nStudy: CT Chest\nFindings: Test {n}\nImpression: Example');doc.output(str(f));return str(f)
files=[make(n) for n in range(1,7)]
files.insert(2,files[0]);files.append(str(HOME/'Study-07.pdf'))
QFileDialog.getOpenFileNames=lambda *a:(files,None)
app.extract=lambda text:['CT','Chest','Yes','Yes','Complete']
answers=iter([True,True,False,True,True,True])
QMessageBox.exec=lambda *a:QMessageBox.Yes if next(answers,True) else QMessageBox.No
QMessageBox.question=lambda *a:QMessageBox.Yes
w.batch();wait()
def counts():return [int(v.text()) for v,b in w.summary_tiles]
print(counts());assert counts()==[8,5,1,1,1,0] and len(rows())==5
for dark in (False,True):
 if w.night!=dark:w.mode.click()
 for size in [(820,540),(1024,640),(1152,710)]:
  w.resize(*size);QTest.qWait(80)
  for i in range(3):
   w.page(i);QTest.qWait(60)
   for b in w.findChildren(QPushButton):
    if b.isVisible():assert not b.text() and b.accessibleName() and b.toolTip() and not b.icon().isNull(),(b.text(),b.objectName())
   if size[0]==1152:shot(('dark' if dark else 'light')+['review4','audit4','history4'][i])
 for n,(val,b) in enumerate(w.summary_tiles):
  b.click();assert w.log.rowCount()==counts()[n]
 w.showlog('Selected')
make(7);w.retry.click();wait()
assert counts()==[8,6,1,1,0,0] and len(rows())==6
w.resume_btn.click();wait();assert counts()==[8,7,1,0,0,0] and len(rows())==7
again=Desk();assert again.log.rowCount()==8
print('Import, filters, retries, persistence, status and icon tests passed.')
