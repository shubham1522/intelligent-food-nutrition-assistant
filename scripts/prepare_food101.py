"""Download Food-101 using torchvision and create deterministic train/val/test folders."""
import argparse,random,shutil
from pathlib import Path
from torchvision.datasets import Food101

def main():
 p=argparse.ArgumentParser(); p.add_argument('--download',action='store_true'); p.add_argument('--limit-per-class',type=int,default=0,help='0 uses all images'); p.add_argument('--seed',type=int,default=42); a=p.parse_args()
 raw=Path('data/raw'); out=Path('data/processed'); ds=Food101(root=str(raw),split='train',download=a.download); classes=ds.classes; random.seed(a.seed)
 for cls in classes:
  files=list((raw/'food-101/images'/cls).glob('*.jpg')); random.shuffle(files)
  if a.limit_per_class: files=files[:a.limit_per_class]
  n=len(files); ntr=int(n*.8); nv=int(n*.1)
  for split,subset in [('train',files[:ntr]),('val',files[ntr:ntr+nv]),('test',files[ntr+nv:])]:
   dest=out/split/cls; dest.mkdir(parents=True,exist_ok=True)
   for f in subset:
    target=dest/f.name
    if not target.exists(): shutil.copy2(f,target)
 print(f'Prepared {len(classes)} classes under {out}.')
if __name__=='__main__': main()
