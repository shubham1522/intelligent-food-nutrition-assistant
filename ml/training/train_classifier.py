"""Train EfficientNet-B0 on an ImageFolder dataset.
Expected: data/processed/{train,val,test}/<class_name>/*.jpg
"""
import argparse,json
from pathlib import Path
import torch
from torch import nn
from torch.utils.data import DataLoader
from torchvision import datasets,models,transforms

def main():
 p=argparse.ArgumentParser(); p.add_argument('--data',default='data/processed'); p.add_argument('--epochs',type=int,default=8); p.add_argument('--batch-size',type=int,default=32); p.add_argument('--lr',type=float,default=1e-3); p.add_argument('--workers',type=int,default=0); args=p.parse_args()
 root=Path(args.data); train_tf=transforms.Compose([transforms.RandomResizedCrop(224),transforms.RandomHorizontalFlip(),transforms.ColorJitter(.15,.15,.15),transforms.ToTensor(),transforms.Normalize([.485,.456,.406],[.229,.224,.225])]); val_tf=transforms.Compose([transforms.Resize(256),transforms.CenterCrop(224),transforms.ToTensor(),transforms.Normalize([.485,.456,.406],[.229,.224,.225])])
 train=datasets.ImageFolder(root/'train',train_tf); val=datasets.ImageFolder(root/'val',val_tf)
 if train.classes!=val.classes: raise SystemExit('Train and val folders must contain identical class folders.')
 device='cuda' if torch.cuda.is_available() else 'cpu'; tl=DataLoader(train,batch_size=args.batch_size,shuffle=True,num_workers=args.workers); vl=DataLoader(val,batch_size=args.batch_size,shuffle=False,num_workers=args.workers)
 model=models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT); model.classifier[1]=nn.Linear(model.classifier[1].in_features,len(train.classes)); model.to(device)
 opt=torch.optim.AdamW(model.parameters(),lr=args.lr); loss_fn=nn.CrossEntropyLoss(); best=0
 for epoch in range(args.epochs):
  model.train(); total=correct=loss_sum=0
  for x,y in tl:
   x,y=x.to(device),y.to(device); opt.zero_grad(); out=model(x); loss=loss_fn(out,y); loss.backward(); opt.step(); loss_sum+=loss.item()*len(y); correct+=(out.argmax(1)==y).sum().item(); total+=len(y)
  model.eval(); vc=vn=0
  with torch.no_grad():
   for x,y in vl:
    x,y=x.to(device),y.to(device); out=model(x); vc+=(out.argmax(1)==y).sum().item(); vn+=len(y)
  acc=vc/max(vn,1); print(f'Epoch {epoch+1}/{args.epochs} train_loss={loss_sum/max(total,1):.4f} train_acc={correct/max(total,1):.3f} val_acc={acc:.3f}')
  if acc>best:
   best=acc; Path('models').mkdir(exist_ok=True); torch.save(model.cpu().state_dict(),'models/food_classifier.pth'); model.to(device); Path('models/class_names.json').write_text(json.dumps(train.classes,indent=2))
 print(f'Best validation accuracy: {best:.4f}. Weights saved in models/.')
if __name__=='__main__': main()
