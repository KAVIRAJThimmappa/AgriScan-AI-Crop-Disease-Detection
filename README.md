# AI Crop Disease Detection — Starter Project

A college-project starter with a React frontend, Flask API, SQLite scan history, and a TensorFlow CNN training pipeline.

## Important: real AI vs demo mode
The site starts in **setup mode**. It accepts an image and checks the backend, but it will not invent a disease or confidence score. Real predictions become available only after you download a compatible dataset and train `backend/models/disease_model.keras`.

The included training pipeline is configured for PlantVillage-style folders. PlantVillage is a useful baseline (commonly distributed with 38 classes across 14 crop species), not a universal model for every crop or field condition. Test with local field images before making practical recommendations.

## Requirements
- Windows 10/11
- Python 3.10 or 3.11 recommended
- Node.js LTS (includes npm)
- VS Code

## 1. Open in VS Code
1. Extract this ZIP.
2. In VS Code choose **File → Open Folder** and select `ai-crop-disease-detection`.
3. Open Terminal → New Terminal.

## 2. Start the backend (Windows PowerShell)
```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```
If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```
Backend: http://127.0.0.1:5000

## 3. Start the frontend (second VS Code terminal)
```powershell
cd frontend
npm install
npm run dev
```
Open the local URL printed by Vite, usually http://localhost:5173.

## 4. Add a dataset and train
1. Download the PlantVillage dataset from a reputable dataset host, for example the PlantVillage dataset page on Kaggle: https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset
2. Read and follow the dataset's license/usage terms. Create this folder:
   `backend/datasets/PlantVillage`
3. Arrange it so each class has its own folder, for example:
   `backend/datasets/PlantVillage/Tomato___healthy/`
   `backend/datasets/PlantVillage/Tomato___Early_blight/`
   Keep the dataset's original class folder names.
4. Install the ML dependencies (TensorFlow may require a supported Python version):
```powershell
pip install -r requirements-ml.txt
```
5. From the `backend` folder run:
```powershell
python train_model.py
```
6. The script writes:
   - `backend/models/disease_model.keras`
   - `backend/models/class_names.json`
7. Restart Flask. The API will now use the trained model.

Do not upload a dataset to GitHub if its license does not allow redistribution. Keep large datasets and trained model files out of source control.

## 5. Test
- Open the site.
- Choose a clear leaf image (JPG/PNG/WEBP).
- Submit it.
- Before a model is trained, the app reports that AI is not configured.
- After training, it returns the top class and model score. Treat the score as model confidence, not a guaranteed diagnosis.

## 6. Deploy (after local testing)
- Frontend: deploy `frontend` to Vercel. Set `VITE_API_URL` to your deployed Flask API URL.
- Backend: deploy `backend` to Render or another Python web host. Set `FRONTEND_ORIGIN` to your Vercel domain.
- Add persistent storage for SQLite uploads/history if you need records to survive restarts. For a college demo, use a managed database and object storage before real users.
- TensorFlow model files are large. Check your hosting provider's disk, memory, request timeout, and model-size limits before deploying.
- Never commit `.env`, uploads containing personal data, datasets, or large model binaries.

## Current functionality
- React dashboard and image upload
- Flask API and health endpoint
- Image type/size validation
- SQLite scan history
- Real CNN inference when a trained model is present
- Clear setup message when no model is installed

## Next development milestones
1. Train and validate the model with a held-out test set.
2. Add authentication and role-based admin access.
3. Add cloud database and image storage.
4. Add carefully sourced disease guidance reviewed against local agricultural-extension sources.
5. Add weather integration and deploy with environment variables and persistent storage.
