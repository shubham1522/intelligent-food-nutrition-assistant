from pathlib import Path
import json
import torch
from PIL import Image
from torchvision import models, transforms
from config.settings import settings, project_path

class FoodClassifier:
    def __init__(self):
        self.device='cuda' if torch.cuda.is_available() else 'cpu'; self.model=None; self.classes=[]
        self.weights=project_path(settings.model_path); self.labels=project_path(settings.class_names_path)
        if self.weights.exists() and self.labels.exists(): self.load()
    @property
    def ready(self): return self.model is not None
    def load(self):
        self.classes=json.loads(self.labels.read_text())
        self.model=models.efficientnet_b0(weights=None)
        self.model.classifier[1]=torch.nn.Linear(self.model.classifier[1].in_features,len(self.classes))
        state=torch.load(self.weights,map_location=self.device,weights_only=True); self.model.load_state_dict(state)
        self.model.to(self.device).eval()
    def predict(self,image,top_k=5):
        if not self.ready: raise RuntimeError('Food model is not trained yet. Follow README Phase 2 training steps.')
        tf=transforms.Compose([transforms.Resize(256),transforms.CenterCrop(224),transforms.ToTensor(),transforms.Normalize([.485,.456,.406],[.229,.224,.225])])
        x=tf(image.convert('RGB')).unsqueeze(0).to(self.device)
        with torch.no_grad(): probs=torch.softmax(self.model(x)[0],dim=0)
        vals,idx=probs.topk(min(top_k,len(self.classes)))
        return [{'food':self.classes[i], 'confidence':round(float(v),4)} for v,i in zip(vals.cpu(),idx.cpu())]
classifier=FoodClassifier()
