from pathlib import Path
from config.settings import settings, project_path
class FoodDetector:
    def __init__(self):
        self.model=None; path=project_path(settings.yolo_model_path)
        if path.exists():
            try:
                from ultralytics import YOLO
                self.model=YOLO(str(path))
            except Exception: self.model=None
    @property
    def ready(self): return self.model is not None
    def detect(self,image,confidence=.25):
        if not self.ready: return {'available':False,'message':'Custom food detector weights not installed. Train a YOLO model with labelled food bounding boxes to enable multi-food detection.','detections':[]}
        result=self.model.predict(image,conf=confidence,verbose=False)[0]; names=result.names; out=[]
        for b in result.boxes:
            out.append({'food':names[int(b.cls[0])],'confidence':round(float(b.conf[0]),4),'box':[round(float(v),1) for v in b.xyxy[0].tolist()]})
        return {'available':True,'detections':out}
detector=FoodDetector()
