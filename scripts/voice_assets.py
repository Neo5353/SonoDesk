"""Optional one-time setup. Run online before going offline."""
from pathlib import Path
import urllib.request, hashlib
base='https://raw.githubusercontent.com/dkaraush/tinyasr/c2e03f26442ab2e4b9e14c3919a85eede2f86d84/'
assets={'en-ru-uk.tzf.gz': '5215d4e6c90b9c119f1267862d83833ba5b6ea9c28c5df4ebefe4265e26f2f53', 'silero_vad.onnx.gz': '4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13', 'web/tinyasr.wasm': 'feaf674f85b66ff80243397f3c10f103d5eef92ffae277490601ea45af2eb0e7'}
for name, expected in assets.items():
    url = base + (name if name.startswith('web/') else 'models/' + name)
    dest = Path(__file__).resolve().parents[1] / Path(name).name
    with urllib.request.urlopen(url,timeout=120) as response:
        data=response.read()
    if hashlib.sha256(data).hexdigest()!=expected:
        raise ValueError('Digest mismatch: '+name)
    dest.write_bytes(data)
    print('Verified', dest.name)
