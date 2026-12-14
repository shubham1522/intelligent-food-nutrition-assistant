import argparse
from pathlib import Path
from PIL import Image
p=argparse.ArgumentParser(); p.add_argument('--root',default='data/processed'); a=p.parse_args(); root=Path(a.root)
for split in ['train','val','test']:
 d=root/split
 if not d.exists(): print(f'MISSING {d}'); continue
 classes=sorted(x.name for x in d.iterdir() if x.is_dir()); count=bad=0
 for f in d.rglob('*'):
  if f.is_file():
   try:
    with Image.open(f) as im: im.verify(); count+=1
   except Exception: bad+=1
 print(f'{split}: {len(classes)} classes, {count} readable images, {bad} invalid files')
