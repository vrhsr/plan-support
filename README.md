# Plan Prediction API

FastAPI service for predicting clean plan names, plan types, and LOB from dirty plan names.

## 🚀 Quick Start

**Start the API:**
```powershell
start_api.bat
```

Or manually:
```powershell
.\venv\Scripts\python.exe -m uvicorn main:app --reload
```

**Access the API:**
- Interactive Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

## 📝 Usage

### Using the Interactive Docs (Easiest)
1. Go to http://localhost:8000/docs
2. Click `POST /predict`
3. Click "Try it out"
4. Enter:
   ```json
   {
     "payer_name": "AARP Medicare Complete",
     "dirty_plan_name": "LPPO-AARP MEDICARE ADVANTAGE PATRIOT NO RX TX-0005"
   }
   ```
5. Click "Execute"

### Using Python
```python
import requests

response = requests.post(
    "http://localhost:8000/predict",
    json={
        "payer_name": "AARP Medicare Complete",
        "dirty_plan_name": "LPPO-AARP MEDICARE ADVANTAGE PATRIOT NO RX TX-0005"
    }
)

print(response.json())
```

## 📊 Response Format

```json
{
  "payer_name": "AARP Medicare Complete",
  "dirty_plan_name": "LPPO-AARP MEDICARE ADVANTAGE PATRIOT NO RX TX-0005",
  "clean_plan_name": "LPPO-AARP MEDICARE ADVANTAGE FROM UHC TX-0005 (PPO",
  "plan_type": "PPO",
  "line_of_business": "Medicare"
}
```

## 🛑 Stop the API

Press `Ctrl + C` in the terminal.

## 📁 Files

- `main.py` - FastAPI application
- `start_api.bat` - Startup script
- `requirements.txt` - Dependencies
- `*.joblib` - Trained models (6 files)
- `venv/` - Virtual environment

## ⚠️ Troubleshooting

**Port in use?**
```powershell
.\venv\Scripts\python.exe -m uvicorn main:app --reload --port 8080
```

**Models not loading?**
Ensure all `.joblib` files are in the same directory as `main.py`.
