## ODR Backend (FastAPI)

This is the FastAPI backend for the ODR Project. For full end-to-end setup, see the root README in the repository root.

### Quick Start

1) Create and activate a virtual environment (Windows PowerShell):
```powershell
cd "D:\ODR Project\odr_backend"
python -m venv venv
venv\Scripts\Activate.ps1
```

2) Install dependencies:
```powershell
pip install -r requirements.txt
```

3) Create `.env` in `odr_backend/` (do not commit secrets):
```env
SECRET_KEY=change-me
MONGO_URI=mongodb://localhost:27017
MONGO_DB=odr
CORS_ORIGINS=*
AI_PROVIDER=mock
# HUGGINGFACE_API_TOKEN=<YOUR_HF_TOKEN>
# TESSERACT_CMD=C:\\Program Files\\Tesseract-OCR\\tesseract.exe
```

4) Run the server:
```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Notes
- If using Hugging Face, set `AI_PROVIDER=huggingface` and add `HUGGINGFACE_API_TOKEN` in `.env` (not in Git).
- Requires MongoDB running and reachable via `MONGO_URI`.


