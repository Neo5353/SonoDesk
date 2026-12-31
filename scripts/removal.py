from pathlib import Path
p=Path('build/win')
with open('build/remove.nsh','w') as f:
 for x in p.iterdir():
  print(('RMDir /r' if x.is_dir() else 'Delete')+' "$INSTDIR\\'+x.name+'"',file=f)
 for name in ['history.py','Inter.ttf','design.py','access.py','app.py','desktop.py','voice.py','engine.py','config.ini','sonoscribe2_prompt.txt','*-LICENSE','tinyasr.wasm','en-ru-uk.tzf.gz','silero_vad.onnx.gz','Guide.html','worksheet.png']:print('Delete "$INSTDIR\\'+name+'"',file=f)
