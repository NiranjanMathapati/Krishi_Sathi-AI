---
title: KrishiSathi AI
emoji: 🌿
colorFrom: green
colorTo: yellow
sdk: gradio
app_file: spaces/app.py
---

# KrishiSathi AI 🌿

**Smart Crop Care, Better Farming**

KrishiSathi AI is an AI-powered crop disease detection system for Indian farmers. Upload a photo of a crop leaf and receive disease identification, management guidance, and prevention tips — in English, Kannada, or Hindi.

---

## ⚠️ Important Disclaimer

- Predictions are **AI-generated possibilities**, not guaranteed diagnoses.
- The model was trained on the PlantVillage dataset (controlled conditions). Performance on real farm photographs may vary.
- **Always consult a certified agricultural expert or Krishi Vigyan Kendra (KVK)** for confirmed diagnosis and safe treatment advice.
- KrishiSathi AI does not prescribe pesticides, dosages, or specific chemical treatments.

---

## 📋 Required Software

Before starting, make sure you have installed:

| Software | Version | Download |
|---|---|---|
| Python | 3.10 or newer | https://www.python.org/downloads/ |
| Node.js | 18 or newer | https://nodejs.org/ |
| npm | Comes with Node.js | — |
| Git (optional) | Any version | https://git-scm.com/ |

To check your versions, open a terminal (Command Prompt or PowerShell) and type:

```
python --version
node --version
npm --version
```

---

## 🔑 Gemini API Key (Required for Full AI Guidance)

KrishiSathi AI uses the Google Gemini API to generate farmer-friendly disease explanations.
The backend uses the supported `gemini-3.5-flash-lite` model by default. Override it with
the server-only `GEMINI_MODEL` environment variable if needed.

### How to get a Gemini API key (free):
1. Go to: https://aistudio.google.com/app/apikey
2. Sign in with your Google account.
3. Click **Create API Key**.
4. Copy the key.

### How to configure it:
1. Open the `backend/` folder.
2. Create a file called `.env` (copy from `.env.example`):

```
copy backend\.env.example backend\.env
```

3. Open `backend\.env` in Notepad and replace `your_gemini_api_key_here` with your actual key:

```
GEMINI_API_KEY=AIza...your_actual_key_here
```

> **Important:** Never share your `.env` file or commit it to Git.

> **If you skip this step:** The app still works! You will see basic fallback guidance in English only. A message will clearly tell you that Gemini is not configured.

---

## 🚀 Setup Instructions (Windows)

### Step 1 — Set up the Backend

Open **PowerShell** or **Command Prompt** and run:

```powershell
# Navigate to the backend folder
cd path\to\KrishiSathi-AI\backend

# Create a Python virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate

# Install required Python packages
pip install -r requirements.txt
```

> ⏳ The first install may take several minutes because it downloads PyTorch and Transformers.

### Step 2 — Start the Backend

In the same terminal (with the venv activated):

```powershell
python main.py
```

You should see:

```
INFO:     Loading image-classification model …
INFO:     Model loaded successfully.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

> ⏳ The **first time** the backend starts, it downloads the `neghani/plantvillage-resnet18` model from Hugging Face (~45 MB). This requires an internet connection. Subsequent starts use the cached model.

> Leave this terminal open. The backend must keep running.

### Step 3 — Set up and Start the Frontend

Open a **new** PowerShell or Command Prompt window:

```powershell
# Navigate to the frontend folder
cd path\to\KrishiSathi-AI\frontend

# Install Node.js packages (only needed once)
npm install

# Start the development server
npm run dev
```

You should see:

```
  VITE v6.x  ready in xxx ms
  ➜  Local:   http://localhost:5173/
```

### Step 4 — Open the Application

Open your web browser and go to:

```
http://localhost:5173
```

---

## 🧪 How to Test the Application

### Test 1: Health check
Open a browser or use PowerShell to check the backend is running:
```powershell
Invoke-WebRequest http://localhost:8000/health | Select-Object -ExpandProperty Content
```
Expected: `{"status":"ok","service":"KrishiSathi AI Backend"}`

### Test 2: Upload a leaf image
1. Click **Identify Crop Disease** on the home page.
2. Upload a `.jpg` or `.png` image of a plant leaf.
3. Click **Analyse Image**.
4. You should see the top-3 predictions with model scores.

### Test 3: Get guidance
5. Click **Get Management Guidance**.
6. If your Gemini API key is configured, you will see a full AI explanation.
7. If not, you will see a clearly labelled basic fallback.

### Test 4: Language switching
8. Use the language selector in the top-right corner to switch between English, ಕನ್ನಡ, and हिन्दी.
9. Click **Analyse Image** again to get guidance in your selected language.

### Test 5: Invalid file handling
- Try uploading a `.txt` or `.pdf` file — you should see a clear error message.
- Try uploading a file larger than 10 MB — you should see a size error.

### Automated checks

The test-only backend dependency set avoids installing the large ML runtime:

```powershell
cd backend
pip install -r requirements-test.txt
python -m pytest -q
```

Run the frontend checks from `frontend/`:

```powershell
npm ci
npm run test
npm run lint
npm run build
```

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check if the backend is running |
| POST | `/predict` | Upload a leaf image, get top-3 predictions |
| POST | `/recommendations` | Get disease guidance in a selected language |

### Example: Test /predict with curl
```powershell
curl -X POST http://localhost:8000/predict -F "file=@your_leaf_image.jpg"
```

### Interactive API docs
When the backend is running, visit: http://localhost:8000/docs

---

## ☁️ Deployment setup

Deployment is prepared but is not created automatically. The backend uses the root `Dockerfile` and `render.yaml`; the frontend uses the Vercel settings below and `frontend/vercel.json` for SPA routing.

> **Hugging Face free-tier note:** the current FastAPI backend needs a Docker Space, and Hugging Face requires PRO for Docker Spaces, even on CPU Basic hardware. Free personal accounts can host Gradio ZeroGPU Spaces instead, which would require adapting this app. A Static Space cannot run this backend or read server secrets.

### Free Hugging Face ZeroGPU demo

An optional Gradio UI is provided at `spaces/app.py` for accounts eligible to host ZeroGPU Spaces. It reuses the classifier and recommendation engine while leaving the React/Vite and FastAPI applications intact.

1. Create a Hugging Face Space with the **Gradio** SDK, choose **Private** visibility, and select **ZeroGPU** hardware. Free hosting eligibility requires an account in good standing, a verified email, and an account older than 30 days; check the current ZeroGPU requirements and limits before the judging session.
2. Push this development branch to the Space repository. The Space reads its Gradio app metadata from this README and dependencies from the root `requirements.txt`.
3. In **Settings → Variables and secrets**, add `GEMINI_API_KEY` as a **Secret**. Optionally set `GEMINI_MODEL`; the default is `gemini-3.5-flash-lite`.
4. Invite each judge as a collaborator on the private Space. Judges need their own Hugging Face accounts to open it. Share the Space URL after their access is granted.

This route hosts the Gradio UI on Hugging Face, so a separate Vercel frontend is not needed for the free judge demo. The existing Vercel deployment instructions below remain for the React frontend with a separate backend.

### Backend — Render

1. Choose the Vercel project name first so you know its expected `https://<project-name>.vercel.app` origin. In Render, create a Blueprint from this repository and select the development branch you want to deploy.
2. Render reads `render.yaml` at the repository root. It builds the Docker image and uses `/health` as the health check.
3. The Blueprint selects a 1 CPU / 2 GB memory service because the image-classification model needs more memory than Render's 512 MB default. Review the current plan and billing in Render before creating the service.
4. When Render prompts for the `sync: false` values, enter `GEMINI_API_KEY` in its private environment-variable flow and set `CORS_ORIGINS` to the planned Vercel origin. The key stays on the backend and is never added to frontend settings.
5. After Vercel assigns the site URL, confirm `CORS_ORIGINS` matches that exact origin, for example `https://your-site.vercel.app`. Add additional origins as a comma-separated list. Do not include a trailing slash.

### Frontend — Vercel

1. Import the repository into Vercel and select the same development branch.
2. Set **Root Directory** to `frontend`. The build command is `npm run build` and the output directory is `dist`.
3. After Render creates the backend, add `VITE_API_BASE_URL` with its URL, for example `https://your-api.onrender.com`, and redeploy the frontend. This value is public browser configuration; never put API keys in a `VITE_` variable.
4. Deploy the frontend, then update the backend's `CORS_ORIGINS` to the resulting Vercel origin and redeploy the backend if needed.

### Verify the live setup

Open `https://your-api.onrender.com/health` and confirm it returns `status: ok`. Then try a supported image and an invalid file from the Vercel site. Keep the Gemini key only in Render's environment settings. Do not commit either backend `.env` or production secrets.

Render's Blueprint supports Docker services, health checks, and dashboard-provided `sync: false` values for secrets; see the [Render Blueprint reference](https://render.com/docs/blueprint-spec). Vercel documents project root directories and build settings in [Configure a Build](https://vercel.com/docs/builds/configure-a-build).

---

## 📁 Project Structure

```
KrishiSathi-AI/
├── backend/
│   ├── main.py              # FastAPI app — entry point, routes, CORS
│   ├── predict.py           # HuggingFace image classifier
│   ├── recommendations.py   # Gemini AI guidance generator
│   ├── knowledge_base.py    # Curated disease knowledge base (editable)
│   ├── requirements.txt     # Python dependencies
│   ├── requirements-test.txt# Lightweight backend test dependencies
│   ├── tests/               # API and recommendation regression tests
│   ├── .env.example         # Template for environment variables
│   └── .env                 # YOUR keys (never commit this!)
│
├── frontend/
│   ├── src/
│   │   ├── App.tsx                    # Root app with routing
│   │   ├── main.tsx                   # React entry point
│   │   ├── index.css                  # Global styles + Tailwind
│   │   ├── components/
│   │   │   ├── Navbar.tsx             # Top navigation + language selector
│   │   │   ├── Footer.tsx             # Footer
│   │   │   ├── ImageUpload.tsx        # Drag-drop / camera image upload
│   │   │   ├── PredictionCard.tsx     # Shows top-3 predictions with scores
│   │   │   ├── RecommendationCard.tsx # Shows AI-generated guidance
│   │   │   └── LoadingSpinner.tsx     # Loading indicator
│   │   ├── pages/
│   │   │   ├── HomePage.tsx           # Landing page
│   │   │   ├── DetectPage.tsx         # Upload + predict + recommend flow
│   │   │   └── AboutPage.tsx          # About, limitations, tech stack
│   │   ├── hooks/
│   │   │   └── useApi.ts              # API call functions (predict, recommend)
│   │   └── types/
│   │       ├── index.ts               # TypeScript interfaces
│   │       └── translations.ts        # All UI strings in EN/KN/HI
│   ├── index.html
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   ├── vercel.json
│   └── package.json
│
├── .github/workflows/ci.yml
├── render.yaml
├── .gitignore
└── README.md
```

---

## ❌ Common Errors and Fixes

### Error: `python` not recognised
**Fix:** Install Python from https://www.python.org/downloads/ and make sure to tick "Add Python to PATH" during install.

### Error: `ModuleNotFoundError: No module named 'fastapi'`
**Fix:** Make sure your virtual environment is activated:
```powershell
venv\Scripts\activate
pip install -r requirements.txt
```

### Error: `OSError: Can't load model 'neghani/plantvillage-resnet18'`
**Fix:** You need an internet connection the first time. The model (~45 MB) is downloaded and cached in `~/.cache/huggingface/`. Check your connection and try again.

### Error: Prediction returns `503 Service Unavailable`
**Fix:** The model failed to load. Check the backend terminal for the exact error. Often caused by no internet connection on first run, or insufficient RAM (the model needs ~500 MB).

### Error: Frontend shows "Network Error" or "Failed to fetch"
**Fix:** Make sure the backend is running (`python main.py`) before using the frontend. The backend must be on `http://localhost:8000`.

### Error: `'venv\Scripts\activate' is not recognized`
**Fix:** Use PowerShell, not the basic Command Prompt. Or use:
```
.\venv\Scripts\Activate.ps1
```

### Gemini guidance always shows "Fallback"
**Fix:** Set your `GEMINI_API_KEY` in `backend/.env`. See the **Gemini API Key** section above.

### PowerShell: `&&` is not recognised
**Fix:** Use `;` instead of `&&` in PowerShell, or run each command on a separate line.

---

## 🌱 Adding New Crops and Diseases

The knowledge base is in `backend/knowledge_base.py`. To add a new crop or disease:

1. Open `backend/knowledge_base.py`.
2. Add a new entry to the `DISEASE_KB` dictionary following the existing format.
3. Add any label aliases to the `_ALIASES` dictionary.
4. Restart the backend.

No database or migration is needed — it's just a Python dictionary that agricultural experts can review.

---

## 🔮 Features Requiring Further Configuration

| Feature | Status | Action Required |
|---|---|---|
| Gemini AI guidance | Needs API key | Get key from Google AI Studio |
| GPU acceleration | Auto-detected | Installs CUDA version of PyTorch if GPU available |
| Production deployment | Configuration included | Create Render and Vercel services using the deployment steps above |
| Persistent image storage | Not implemented | Add cloud storage if needed |
| Login / authentication | Not included by design | MVP focuses on core functionality |

---

## 🏆 Built For

This project was built as a hackathon MVP for the **KrishiSathi AI** challenge — an intelligent multilingual recommendation system to help Indian farmers identify crop diseases and access reliable agricultural guidance in their native languages.

---

*KrishiSathi AI — Empowering farmers with knowledge, one leaf at a time. 🌿*
