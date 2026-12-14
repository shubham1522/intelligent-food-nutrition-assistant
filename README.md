# Intelligent Food Recognition & Nutrition Assistant

A full-stack starter application for Indian and international food recognition, nutrition estimation and meal tracking. It includes Streamlit UI, FastAPI REST API, MongoDB storage with a local JSON fallback, EfficientNet-B0 training/inference, optional YOLO detector integration, portion-based nutrition calculations and basic personalized energy estimates.

> **Model/data transparency:** This ZIP contains the model training and inference code, not trained food-classifier or food-detector weights. Food-101 and Indian-food datasets must be downloaded/curated and the model trained before image recognition is active. The nutrition CSV is a small illustrative starter dataset; values vary by recipe and are not medical advice.

## Requirements
- Python 3.10 or 3.11 recommended
- 8 GB RAM recommended for modest experiments; GPU helps but is not required
- Disk space for Food-101 (large download) and model artifacts
- Optional MongoDB; the app falls back to `data/local_store.json` if MongoDB is unavailable

## Windows PowerShell setup
```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
Copy-Item .env.example .env
```
Run the UI and API in separate terminals from the project root:
```powershell
streamlit run app.py
```
```powershell
.\.venv\Scripts\Activate.ps1
uvicorn backend.main:app --reload
```
- UI: http://localhost:8501
- API health: http://127.0.0.1:8000/health
- API docs: http://127.0.0.1:8000/docs

Run tests:
```powershell
python -m pytest -q
```

## Phase 2: Prepare and train food classifier
Food-101 is downloaded through torchvision. This requires a stable internet connection and substantial disk space.
```powershell
python scripts/prepare_food101.py --download
```
For a quick smoke test, limit images per class (not suitable for final evaluation):
```powershell
python scripts/prepare_food101.py --download --limit-per-class 100
```
The script creates `data/processed/{train,val,test}/<class>/`. Add Indian food images under the same split/class structure, ensuring each split has the same class folders. Use properly licensed datasets and avoid duplicate images across splits.

Train EfficientNet-B0:
```powershell
python ml/training/train_classifier.py --epochs 8 --batch-size 16
```
If you have a CUDA-compatible NVIDIA GPU, install the matching PyTorch build from https://pytorch.org/get-started/locally/. If CPU-only, use a smaller batch size and expect training to take longer. The best validation checkpoint is saved to `models/food_classifier.pth` and labels to `models/class_names.json`.

Restart Streamlit/API after training; the classifier loads weights at process startup. To evaluate rigorously, add a separate test evaluation script and report per-class precision/recall, macro-F1, confusion matrix and top-1/top-5 accuracy. Do not report training accuracy as test accuracy.

## Indian food classes
Create folders such as `data/processed/train/dosa`, `.../idli`, `.../biryani`, `.../samosa`, etc. Mirror exactly the same class names in train/val/test. For a meaningful model, collect diverse images, balanced examples, varied lighting, plating and camera angles. The Food-101 script alone only covers its 101 international categories; Indian food support requires adding labelled Indian images and retraining the combined model.

## Multi-food detection (YOLO)
The app has a YOLO adapter. It only activates when you provide `models/food_detector.pt`, trained on food bounding-box annotations. A classifier predicts the main food category; it does not locate multiple foods. To train YOLO, prepare a licensed detection dataset in Ultralytics YOLO format with `images/{train,val}` and `labels/{train,val}`, create a dataset YAML, and train with `yolo detect train model=yolo11n.pt data=your-food-data.yaml epochs=100 imgsz=640`. Copy the resulting `best.pt` to `models/food_detector.pt`. Detection quality depends on annotations and evaluation.

## Portion and nutrition logic
A single RGB photo cannot reliably determine exact mass or volume without scale/depth/reference information. This application asks the user to enter/confirm serving grams and scales the per-100g nutrient record linearly. The starter CSV is illustrative; replace it with verified, source-attributed food composition data and recipe-specific mappings before real-world use. USDA FoodData Central: https://fdc.nal.usda.gov/ .

## API overview
- `GET /health`
- `POST /api/auth/register` and `/api/auth/login`
- `POST /api/food/recognize` (requires trained classifier weights)
- `GET /api/food/nutrition/{food}?grams=100`
- `POST /api/meals/` (token, food, grams, meal_type)
- `GET /api/meals/?token=...`

## Docker
```powershell
docker compose up --build
```

## Security and production hardening
This is a functional portfolio project baseline, not a certified medical product or hardened production deployment. Before public deployment: set a strong unique JWT secret, add HTTPS, rate limiting, file scanning, strict CORS, refresh-token strategy, account verification/password reset, database backups, structured audit logging, privacy/consent controls, secrets management, monitoring, model versioning and security review. Avoid collecting unnecessary sensitive health information.
