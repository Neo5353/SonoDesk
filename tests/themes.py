import tempfile,os,time
tmp=tempfile.TemporaryDirectory()
os.environ.update(SONO_HOME=tmp.name,QT_QPA_PLATFORM='offscreen',SONO_REDUCE_MOTION='1')
from app import *
from access import Session
from PySide6.QtTest import QTest
from design import dark
a=QApplication([]);s=Session(Desk);s.reveal()
pw=uuid.uuid4().hex
def shot(obj,n):
 QTest.qWait(80)
 if os.getenv('QT_SCALE_FACTOR','1')=='1':assert obj.grab().save('build/'+n+'.png')
shot(s.gate,'first')
s.gate.mode.click();assert dark()
s.gate.entry.setText(pw);s.gate.confirm.setText(pw);s.gate.go()
w=s.window;assert w.night
s.lock();shot(s.gate,'darklogin');s.gate.mode.click();shot(s.gate,'lightlogin');s.gate.entry.setText(pw);s.gate.go();assert not w.night
for k,mod in enumerate(['USG','CT','MRI','X-ray','CT','USG','MRI','X-ray']):
 save(str(k),'2026-12-'+str(20+k),[mod,['Renal ultrasound','Abdomen and pelvis','Lumbar spine','Chest','Paranasal sinuses','Thyroid','Right knee','Left wrist'][k],'Yes','No' if k in (2,4) else 'Yes','Check' if k in (2,4) else 'Complete'])
w.date.setDate(QDate(2026,12,1));w.refresh()
w.loaded(('Study: Renal Ultrasound\n\nFindings:\nRight kidney 10.5 cm\nLeft kidney 11.4 cm',Path('build/worksheet.png').read_bytes(),Path('review.pdf')))
for theme in ['light','dark']:
 if w.night!=(theme=='dark'):w.mode.click()
 assert w.night==dark()
 for es in [False,True]:
  w.spanish=es;w.translate()
  for i in (0,1):
   w.page(i)
   for width,height in [(820,540),(1024,640),(1366,768),(1152,710)]:
    w.resize(width,height);QTest.qWait(75)
    for b in w.findChildren(QPushButton):
     if b.isVisible():
      assert b.width()>=b.fontMetrics().horizontalAdvance(b.text())+(21 if not b.icon().isNull() else 0),(b.text(),b.width())
      assert b.height()>=b.fontMetrics().height()
    if width==1152 and not es:shot(w,theme+['report','audit'][i])
   w.search.setText('thyroid');assert sum(not w.table.isRowHidden(j) for j in range(8))==1;w.search.clear()
assert Desk().night
print('32 layout checks + lock theme, search and persistence PASS')
