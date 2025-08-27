## ODR Project

An Online Dispute Resolution (ODR) system with a FastAPI backend and a Flutter Web frontend. Users can register/login, create cases, upload documents for both parties, and generate AI-powered settlement options. MongoDB is used for storage, and Hugging Face Inference Router (optional) is used for text generation.

### Prerequisites
- Python 3.11 (recommended) and virtualenv
- Flutter SDK (for Web; Chrome recommended)
- Git
- MongoDB instance (Atlas or local)

### Quick Start (Local LAN + Flutter Web)

1) Get your machine IPv4 address

```powershell
ipconfig | findstr /i "IPv4"
```

Copy the IPv4 address and update the Flutter frontend default base URL in `odr_frontend/lib/main.dart` at this line (replace the IP with yours):

```dart
defaultValue: 'http://192.168.10.3:8000',
```

2) Start the backend (in a new terminal window)

```powershell
cd "D:\ODR Project\odr_backend"
venv\Scripts\Activate.ps1
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

3) Start the frontend (in another new terminal window)

```powershell
cd "D:\ODR Project\odr_frontend"
flutter pub get
flutter run
```

This will launch the Flutter app (typically in Chrome). The app expects the backend at `http://<your-ip>:8000` because of the default in `main.dart`.

4) Open MongoDB (Atlas)

Open the MongoDB Atlas project overview in your browser:

[MongoDB Atlas Project](https://cloud.mongodb.com/v2/689dcb8cec3ca75961be19c3#/overview)

Ensure your MongoDB connection string is valid and accessible from your machine (e.g., whitelist your IP on Atlas).

### Environment Configuration

Create a `.env` file in `odr_backend/` (same folder as `app/`) if you want to use environment-based settings. Example:

```env
SECRET_KEY=change-me
MONGO_URI=mongodb://localhost:27017
MONGO_DB=odr
CORS_ORIGINS=*

# Choose AI provider: "huggingface" or "mock"
AI_PROVIDER=huggingface

# Add your token here (do not commit real tokens to git):
HUGGINGFACE_API_TOKEN=<YOUR_HF_TOKEN>

# Optional if using Tesseract OCR on Windows for images
# TESSERACT_CMD=C:\\Program Files\\Tesseract-OCR\\tesseract.exe
```

Notes:
- If you prefer not to use Hugging Face yet, set `AI_PROVIDER=mock` to avoid external calls.
- If you are using MongoDB Atlas, replace `MONGO_URI` with your Atlas connection string.

### What the App Does
- Auth (register/login) with JWT
- Create a case and upload documents (PDF/DOCX/images). Text is extracted (pdfminer/docx/ocr) and stored.
- Generate settlement options using uploaded content and AI.

### Troubleshooting
- Backend cannot start: ensure `.env` has `SECRET_KEY` and `MONGO_URI`, and that MongoDB is reachable.
- Hugging Face errors: verify `AI_PROVIDER=huggingface` and a valid `HUGGINGFACE_API_TOKEN`.
- Frontend cannot connect: confirm you updated the IP in `odr_frontend/lib/main.dart` and that the backend is reachable at `http://<your-ip>:8000`.
- Windows PowerShell execution policy: if venv activation is blocked, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in the same window.

### Development Tips
- CORS is open by default (`*`). Adjust in `odr_backend/app/config.py` if needed.
- To run Flutter with a custom base URL without editing code, you can also build with:

```powershell
flutter run -d chrome --dart-define=BASE_URL=http://<your-ip>:8000
```

### License
Proprietary (or add your preferred license here).


