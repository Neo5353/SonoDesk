import tempfile,os
t=tempfile.TemporaryDirectory();os.environ.update(QT_QPA_PLATFORM='offscreen',SONO_HOME=t.name)
from app import *
from PySide6.QtTest import QTest
a=QApplication([]);s=Session(Desk)
assert s.locked and not s.gate.isVisible() and not s.window
(HOME/'open.request').touch();QTest.qWait(720);assert s.gate.isVisible()
o=s.gate.findChild(__import__('access').Orbit);initial=o.phase;QTest.qWait(210);assert o.phase>initial
p=uuid.uuid4().hex;s.gate.entry.setText(p);s.gate.confirm.setText(p);s.gate.go()
w=s.window
for i in range(4):
 w.page(i%2);QTest.qWait(320);assert w.stack.graphicsEffect().opacity()==1
s.lock();assert s.locked and not w.isVisible()
print('Silent start, login motion, page transitions and lock PASS')
