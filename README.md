# 📚 AI Catalogue Engine

A full-stack web app that generates beautiful, AI-powered product catalogues with auto-generated descriptions (via LLM) and images (via Pollinations.ai), exportable as PDF.

---

## 🏗️ Project Structure

```
catalogue engine/
├── backend/
│   ├── main.py                   # FastAPI entrypoint
│   ├── requirements.txt
│   ├── .env.example
│   ├── models/
│   │   └── product.py            # Pydantic models
│   ├── routes/
│   │   └── catalogue.py          # API routes
│   ├── services/
│   │   ├── ai_service.py         # LLM description generation
│   │   ├── image_service.py      # Pollinations.ai image URLs
│   │   ├── template_service.py   # 3 HTML catalogue templates
│   │   └── pdf_service.py        # WeasyPrint HTML→PDF
│   └── utils/
└── frontend/app/
    ├── src/
    │   ├── components/
    │   │   ├── ProductForm.jsx
    │   │   ├── TemplateSelector.jsx
    │   │   ├── CataloguePreview.jsx
    │   │   └── DownloadButton.jsx
    │   ├── pages/Home.jsx
    │   ├── services/api.js
    │   └── index.css
    ├── index.html
    ├── package.json
    └── vite.config.js
```

---

## ⚡ Quick Start

### 1. Backend

```powershell
cd "d:\catalogue engine\backend"

# Create & activate virtual environment
python -m venv venv
.\venv\Scripts\Activate

# Install dependencies
pip install -r requirements.txt

# Set up environment (copy and edit)
Copy-Item .env.example .env
# Edit .env — add your OPENAI_API_KEY
# (Without a key, AI descriptions fall back to template text)

# Start server
python main.py
# → http://localhost:8000
# → http://localhost:8000/docs  (Swagger UI)
```

### 2. Frontend

```powershell
cd "d:\catalogue engine\frontend\app"
npm install   # (if not already done)
npm run dev
# → http://localhost:5173
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/preview-catalogue` | Returns HTML preview |
| POST | `/generate-catalogue` | Returns downloadable PDF |

### Sample Request

```json
POST /preview-catalogue
{
  "catalogue_title": "My Product Line",
  "template": "modern",
  "accent_color": "#6c63ff",
  "products": [
    {
      "name": "Pro Headphones",
      "price": 249.99,
      "currency": "USD",
      "description": null,
      "image_url": null,
      "specifications": [
        { "key": "Driver", "value": "40mm" },
        { "key": "Battery", "value": "30hr" }
      ]
    }
  ]
}
```

---

## 🤖 AI Features

### Description Generation
- Uses OpenAI-compatible LLM (configure via `.env`)
- Falls back to template description if API key is missing
- Timeout: 20 seconds per product

### Image Generation (Pollinations.ai)
- No API key required
- URL format: `https://image.pollinations.ai/prompt/{encoded_prompt}?width=800&height=800&seed={seed}`
- Deterministic seeds based on product name for consistent results

---

## 🎨 Templates

| Template | Style |
|----------|-------|
| `modern` | Card grid with vibrant accent colours |
| `minimal` | Clean list, editorial typography |
| `premium` | Dark luxury with gold accents |

---

## 🔧 Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | LLM API key | (empty = fallback mode) |
| `OPENAI_BASE_URL` | LLM API base URL | `https://api.openai.com/v1` |
| `OPENAI_MODEL` | Model name | `gpt-3.5-turbo` |
| `ALLOWED_ORIGINS` | CORS origins | `http://localhost:5173` |

---

## 📦 Dependencies

**Backend:** FastAPI · Uvicorn · Pydantic v2 · OpenAI SDK · Playwright · python-dotenv

**Frontend:** React 18 · Vite 5 · Tailwind CSS v4 · Axios

> **Note on Playwright (Local Development):** Playwright requires browser binaries. After running `pip install`, you must run `playwright install chromium` inside your virtual environment to download chromium.

---

## 🚀 Production Deployment

This project is configured to deploy the **Backend on Render** (via Docker to support Playwright PDF generation) and the **Frontend on Vercel**.

### 1. Deploy Backend to Render

1. Create a free account on [Render](https://render.com/).
2. Push your project code to a GitHub or GitLab repository.
3. In the Render Dashboard, click **New +** and select **Blueprint**.
4. Connect your repository. Render will automatically detect the `render.yaml` configuration.
5. Provide the following environment variables (which Render will prompt for):
   - `OPENAI_API_KEY`: Your OpenAI API key (or other OpenAI-compatible API provider key).
   - `OPENAI_BASE_URL`: API Base URL (defaults to `https://api.openai.com/v1`).
   - `OPENAI_MODEL`: Model name (defaults to `gpt-3.5-turbo`).
   - `ALLOWED_ORIGINS`: Set this to your frontend URL once deployed on Vercel (e.g., `https://your-app.vercel.app`). You can update this after deploying the frontend.
6. Click **Apply**. Render will build and deploy the Docker image (this will install Python, Playwright, and Chromium automatically).

### 2. Deploy Frontend to Vercel

1. Create a free account on [Vercel](https://vercel.com/).
2. Click **Add New** > **Project** and import your repository.
3. In the project configuration:
   - **Root Directory**: Click *Edit* and select `frontend/app`.
   - **Framework Preset**: Detects `Vite` automatically.
   - **Build and Development Settings**: Defaults are fine (Build Command: `vite build`, Output Directory: `dist`).
4. Under **Environment Variables**, add:
   - `VITE_API_URL`: The URL of your backend service on Render (e.g., `https://catalogue-engine-backend.onrender.com`).
5. Click **Deploy**.
6. Once deployed, copy your Vercel deployment URL (e.g., `https://catalogue-engine-abc.vercel.app`), go back to your Render backend service, and update `ALLOWED_ORIGINS` to include this URL (comma-separated if you want to keep localhost as well).

