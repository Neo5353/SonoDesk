from PySide6.QtCore import Qt,QSize,QRectF
from PySide6.QtGui import QPalette,QColor,QIcon,QPixmap,QPainter,QFontDatabase,QFont,QPen
from PySide6.QtWidgets import QApplication,QPushButton,QWidget
from PySide6.QtSvg import QSvgRenderer
from engine import ROOT,HOME
from pathlib import Path
import os
pref=HOME/'appearance.txt'
def dark():return pref.exists() and pref.read_text().strip()=='dark'
def tones(d):
 return (dict(bg='#10161d',paper='#19222d',rail='#10161d',border='#303e4a',fg='#e5edf3',soft='#a5b6c4',accent='#59dfbf',wash='#1d3e3b',action='#54d9b8',ink='#0b2722',warn='#ffbb88',panel='#121b24',tile='#243240') if d else
 dict(bg='#e8eff4',paper='#ffffff',rail='#f8fbfd',border='#d6e1ea',fg='#22374a',soft='#526b81',accent='#246496',wash='#dceef9',action='#326d9c',ink='#ffffff',warn='#a34833',panel='#f3f8fc',tile='#eff5f9'))
paths={
'yes':'M4 12l5 5 11-11','no':'M6 6l12 12 M6 18L18 6',
'unlock':'M6 10h13v11H5V10h1 M8 10V7a4 4 0 0 1 8 0 M12 14v3',
'clock':'M4 7a9 9 0 1 1-1 8 M3 3v6h6 M12 7v6l4 2',
'retry':'M20 9A8 8 0 0 0 5 7l-2 3 M3 5v5h5 M4 15a8 8 0 0 0 15 2l2-3 M21 19v-5h-5',
'duplicate':'M8 8h13v13H8z M5 16H3V3h13v2',
'review':'M2 12Q12 -2 22 12Q12 26 2 12Z M15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
'sheet':'M3 3h15v7 M3 3v17h7 M3 9h8 M3 14h6 M8 3v17 M17 12v9 M13 17l4 4 4-4',
'pdf':'M4 21V3h9l6 6v2 M13 3v6h6 M7 13h4 M7 17h3 M17 13v8 M13 17l4 4 4-4',
'scan':'M3 8V4h5 M16 4h5v4 M3 16v4h5 M16 20h5v-4 M3 12h5l2-4 4 8 2-4h5',
'audit':'M4 4h16v16H4z M4 9h16 M4 14h16 M10 9v11',
'file':'M5 3h9l5 5v13H5z M14 3v6h5 M8 13h8 M8 17h5',
'plus':'M12 4v16 M4 12h16','save':'M5 4h12l3 3v13H4V4z M8 20v-7h8v7 M8 4v5h7V4',
'paste':'M9 5H5v16h14V5h-4 M9 3h6v5H9z M9 12h6 M9 16h4',
'down':'M12 3v12 M7 10l5 5 5-5 M4 16v4h16v-4',
'audio':'M3 10v4 M7 6v12 M12 3v18 M17 7v10 M21 10v4',
'lock':'M5 10h14v11H5z M8 10V7a4 4 0 0 1 8 0v3 M12 14v3',
'gear':'M3 6h5m4 0h9 M3 12h11m4 0h3 M3 18h4m4 0h10 M8 4h4v4H8z M14 10h4v4h-4z M7 16h4v4H7z',
'help':'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M9 9a3 3 0 1 1 4 3l-1 2 M12 17v.3',
'sun':'M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0 M12 1v2 M12 21v2 M1 12h2 M21 12h2 M4 4l2 2 M18 18l2 2 M4 20l2-2 M18 6l2-2',
'moon':'M20 15A9 9 0 1 1 9 4a8 8 0 0 0 11 11Z',
'zoom':'M16 10A6 6 0 1 1 4 10a6 6 0 0 1 12 0 M15 15l6 6 M7 10h6 M10 7v6',
'back':'M9 5l-7 7 7 7 M2 12h20'}
def icon(key,color,size=17):
 svg=QSvgRenderer(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="none" stroke="{color}" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" d="{paths[key]}"/></svg>'.encode())
 px=QPixmap(size*3,size*3);px.fill(Qt.transparent);p=QPainter(px);svg.render(p);p.end();px.setDevicePixelRatio(3);return QIcon(px)
def appearance(w,toggle=False):
 app=QApplication.instance()
 if not app.property('sonoFont'):
  app.hints=Hints(app);app.installEventFilter(app.hints)
  QFontDatabase.addApplicationFont(str(ROOT/'Inter.ttf'));app.setProperty('sonoFont',True)
 d=dark()
 if toggle:
  d=not d;pref.write_text('dark' if d else 'light')
 w.night=d;c=tones(d);w.colors=c
 pal=app.palette()
 for k,v in [('Window','bg'),('Base','paper'),('Button','paper'),('Text','fg'),('ButtonText','fg'),('WindowText','fg'),('PlaceholderText','soft'),('Highlight','wash'),('HighlightedText','fg')]:pal.setColor(getattr(QPalette.ColorRole,k),QColor(c[v]))
 app.setPalette(pal)
 w.setStyleSheet("""
 QWidget {font-family:"Inter";font-size:10px;font-weight:350;background:transparent;color:$fg}
 QMainWindow,QWidget#gate,QWidget#shell,QDialog,QMenu {background:$bg}
 QWidget#rail {background:$rail;border-right:1px solid $border}
 QWidget#top {background:$paper;border-bottom:1px solid $border}
 QWidget#card {background:$paper;border:1px solid $border;border-radius:13px}
 QWidget#metric {background:$paper;border:1px solid $border;border-radius:10px}
 QLabel#brand {font-size:17px;font-weight:600;letter-spacing:-.6px}
 QLabel#title {font-weight:400;font-size:16px;letter-spacing:-.5px}
 QLabel#big {font-size:18px;font-weight:350;color:$accent}
 QLabel#muted {font-size:10px;color:$soft}
 QLabel#tag,QLabel#over {font-size:10px;font-weight:500;color:$accent;letter-spacing:.5px}
 QLabel#chip {font-size:10px;color:$accent;background:$wash;border-radius:10px;padding:4px 10px}
 QLabel#preview {background:$panel;border:1px dashed $border;border-radius:8px;color:$soft;padding:7px}
 QPlainTextEdit {background:$panel;border-radius:8px;padding:13px;font-size:10px;font-weight:400;border:1px solid $border}
 QLineEdit,QDateEdit {background:$panel;border:1px solid $border;border-radius:6px;padding:7px 10px}
 QDateEdit {min-width:106px} QComboBox,QComboBox QAbstractItemView {background:$paper;color:$fg;padding:6px} QPushButton:checked{background:$wash}
 QPushButton {background:$paper;color:$fg;padding:6px;border:1px solid $border;border-radius:7px}
 QPushButton#railbtn {border:0;background:transparent;text-align:center;padding:7px}
 QPushButton#railbtn:checked {background:$wash;color:$accent;font-weight:500}
 QPushButton#railbtn:hover,QPushButton:hover {background:$tile;color:$accent}
 QPushButton#primary {background:$action;color:$ink;border:1px solid $action;font-weight:500}
 QPushButton#primary:hover {border-color:$fg}
 QPushButton:disabled {color:$soft}
 QPushButton:focus,QPlainTextEdit:focus,QLineEdit:focus {border:1px solid $accent}
 QTableWidget {background:$paper;alternate-background-color:$panel;border:none;selection-background-color:$wash;selection-color:$fg}
 QTableWidget::item {padding-left:9px;padding-right:9px;border-bottom:1px solid $border}
 QCheckBox::indicator {width:13px;height:13px;border:1px solid $soft;border-radius:4px;background:$panel}
 QCheckBox::indicator:checked {background:$action;border:2px solid $accent}
 QHeaderView::section {font-size:10px;font-weight:500;background:$tile;color:$soft;padding:10px;border:0}
 QScrollBar:horizontal {height:10px;background:$tile}
 QScrollBar:vertical {width:10px;background:$tile}
 QScrollBar::handle {background:$soft;border-radius:4px;min-height:18px;min-width:18px}
 QScrollBar::add-line,QScrollBar::sub-line{width:0;height:0}
 QToolTip {background:$paper;color:$fg;border:1px solid $border;padding:5px}
 """.replace('$border',c['border']).replace('$bg',c['bg']).replace('$rail',c['rail']).replace('$paper',c['paper']).replace('$accent',c['accent']).replace('$soft',c['soft']).replace('$fg',c['fg']).replace('$panel',c['panel']).replace('$wash',c['wash']).replace('$action',c['action']).replace('$ink',c['ink']).replace('$tile',c['tile']))
 for b in w.findChildren(QPushButton):
  key=b.property('glyph')
  if b is w.mode:
   key='sun' if d else 'moon';b.setProperty('tip','Switch to light mode' if d else 'Switch to dark mode')
  if key:
   tip=b.property('tip') or {'file':'Reports','audit':'Monthly audit','help':'Guided tour','gear':'Settings','lock':'Lock workspace','plus':'Import PDFs' if b is getattr(w,'add',None) else 'Open worksheet image','audio':'Import voice note (WAV)','zoom':'View worksheet at full size','save':'Save reviewed PDF','paste':'Paste reviewed report'}.get(key,b.text())
   b.setProperty('tip',tip);glyph(b,key,tip,c['ink' if b.objectName()=='primary' else 'accent'])
 if hasattr(w,'logo'):w.logo.setPixmap(icon('scan',c['accent'],26).pixmap(26,26))
 if hasattr(w,'refresh'):w.refresh()
 if hasattr(w,'tabs'):
  if d:
   w.setStyleSheet(w.styleSheet()+'''
    QWidget#rail {background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #53b69f,stop:1 #3d9d8a);border:none}
    QWidget#rail QLabel,QWidget#rail QPushButton#railbtn {color:#092c2c}
    QWidget#rail QPushButton#railbtn:hover {background:#77cbb5}
    QWidget#rail QPushButton#railbtn:checked {background:#103a38;color:#c5fff2}
   ''')
   w.logo.setPixmap(icon('scan','#092c2c',26).pixmap(26,26))
   for b in w.findChildren(QPushButton,'railbtn'):
    k=b.property('glyph');ic=icon(k,'#0c3231');ic.addPixmap(icon(k,'#b0f6e4').pixmap(16,16),QIcon.Normal,QIcon.On);b.setIcon(ic)
 w.update()

from PySide6.QtCore import QObject,QEvent
from PySide6.QtWidgets import QMessageBox
def glyph(b,k,tip,col):
 b.setToolTip(tip);b.setAccessibleName(tip);b.setText('');b.setIcon(icon(k,col));b.setIconSize(QSize(17,17));b.setFixedSize(34,32)
class Hints(QObject):
 def eventFilter(self,o,e):
  if e.type()==QEvent.Show and isinstance(o,QMessageBox):
   o.setStyleSheet('QMessageBox {background:'+tones(dark())['paper']+';} QMessageBox QWidget{font-size:10px;}')
   for b in o.buttons():
    ok=o.standardButton(b) in (QMessageBox.Yes,QMessageBox.Ok)
    glyph(b,'yes' if ok else 'no',b.text().replace('&','') or b.accessibleName(),tones(dark())['accent' if ok else 'warn'])
  return False
