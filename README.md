# ⚡ GEO Auditor (Generative Engine Optimization Auditor)

> **Role:** Product Developer (AI Products) Take-Home Solution | **Company:** Phaze AI  
> **Built with:** FastAPI Backend, Streamlit UI, Groq / Grok LLM API (`llama-3.3-70b-versatile`), BeautifulSoup4, ReportLab PDF Engine, Docker, GitHub Actions CI/CD.

---

## 🎬 Working Project Video Walkthrough

![GEO Auditor Interactive Demo](C:\Users\sinha\.gemini\antigravity-ide\brain\cb50bed9-0990-47da-b060-d6782fd7c5b3\geo_auditor_demo.webp)

---

## ☁️ Streamlit Community Cloud Deployment (3-Click Setup)

This repository is **100% Streamlit Community Cloud compatible**:

1. Push code to your GitHub repo ([https://github.com/KISHANSINHAA/phaze-ai.git](https://github.com/KISHANSINHAA/phaze-ai.git)).
2. Log into [share.streamlit.io](https://share.streamlit.io/) and click **New App**.
3. Select repository `KISHANSINHAA/phaze-ai`, branch `main`, and main file path `app.py`.
4. *(Optional)* Add your API key in **Advanced Settings -> Secrets**:
   ```toml
   GROQ_API_KEY = "YOUR_GROQ_API_KEY"
   ```
5. Click **Deploy!** 🎉

---

## ⚡ GitHub Actions CI/CD Pipeline

The repository includes a automated GitHub Actions workflow (`.github/workflows/ci-cd.yml`):
- **Lint & Syntax Check**: Automatically compiles and verifies Python modules on every push (`py_compile`).
- **Docker Container Build**: Builds `geo-auditor:latest` container and verifies runtime health.

---

## 📁 Repository Structure

```
GEO_task/
├── .github/
│   └── workflows/
│       └── ci-cd.yml       # GitHub Actions CI/CD automation pipeline
├── app.py                  # Streamlit Cloud root entrypoint
├── Dockerfile              # Docker container build script
├── docker-compose.yml      # Multi-container orchestration
├── .env.example            # Environment variable template
├── .gitignore              # Git ignore rules
├── GEO_Auditor_Hiring_Task.pdf # Original task document
├── README.md               # Complete documentation & architectural defense
├── requirements.txt        # Python dependencies
├── backend/
│   ├── __init__.py
│   ├── main.py             # FastAPI entry point & REST API routes
│   ├── auditor.py          # Core 5 GEO check modules & scoring engine
│   ├── scraper.py          # Live web scraper & robots.txt / JSON-LD parser
│   ├── llm_client.py       # Groq / Grok LLM integration
│   ├── pdf_generator.py    # ReportLab PDF report generator
│   └── models.py           # Pydantic data schemas
├── frontend/
│   ├── __init__.py
│   ├── app.py              # Streamlit interactive UI dashboard
│   └── styles.css          # Glassmorphic high-contrast CSS styling
└── reports/
    └── sample_reports.json # Pre-rendered audit reports for 3 real businesses
```

---

## 🐳 Docker Hub Repository

The pre-built Docker container image is hosted on Docker Hub:
```bash
# Pull image from Docker Hub
docker pull kishansinha2207/geo-auditor:latest

# Run container
docker run -d -p 8000:8000 -p 8502:8502 --name geo_auditor kishansinha2207/geo-auditor:latest
```

---

## 🚀 How to Run

### Option 1: Pull from Docker Hub & Run (Fastest)
```bash
# 1. Pull pre-built container from Docker Hub
docker pull kishansinha2207/geo-auditor:latest

# 2. Run container
docker run -d -p 8000:8000 -p 8502:8502 --name geo_auditor kishansinha2207/geo-auditor:latest
```
Open **http://localhost:8502** in your browser.

### Option 2: Docker Compose (Local Build)
```bash
docker-compose up -d --build
```

### Option 3: Local Python Execution
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start FastAPI Backend (Terminal 1)
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload

# 3. Launch Streamlit UI (Terminal 2)
python -m streamlit run app.py --server.port 8502
```
Open **http://localhost:8502** in your browser.

---

## 🎯 What We Built & Why We Chose These 5 GEO Checks

Traditional SEO tools focus on Google rank tracking, keyword density, and backlink volume. In **AI Search** (ChatGPT, Perplexity, Claude, Google AI Overviews), LLMs extract answers using **RAG (Retrieval-Augmented Generation)**, vector search, and Knowledge Graph entity verification.

We built **5 Deep & Defensible GEO Check Modules**:

### 1. AI Crawler & Protocol Accessibility (20% Weight)
* **Why it's in here:** If a business's `robots.txt` blocks `GPTBot`, `ClaudeBot`, `PerplexityBot`, or `Google-Extended`, AI models cannot crawl or refresh content from that site. The business becomes completely invisible in real-time AI searches.
* **Evidence:** Parses `robots.txt` and meta headers for explicit disallow rules per AI crawler.

### 2. Entity & Knowledge Graph Integrity via JSON-LD (25% Weight)
* **Why it's in here:** LLMs rely on machine-readable JSON-LD schemas (`Organization`, `SoftwareApplication`, `LocalBusiness`) with `@id` anchors and `sameAs` URI links (to Wikidata, Wikipedia, LinkedIn, Crunchbase) to verify real-world entities without hallucinating brand details.
* **Evidence:** Extracts and validates raw `<script type="application/ld+json">` scripts, identifying missing `@type`, `@id`, and `sameAs` arrays.

### 3. Direct Answer Density & RAG Chunk Extraction Readiness (25% Weight)
* **Why it's in here:** RAG engines slice web pages into 200–500 word vector chunks. Pages with single H1 structures, concise definition sentences (<30 words) placed directly beneath headings, and clean HTML tables are cited up to **3.2x more frequently** in AI answers.
* **Evidence:** Measures exact H1/H2 heading ratios, concise definition paragraph counts, and structured list/table density.

### 4. E-E-A-T & Authority Anchor Signals (15% Weight)
* **Why it's in here:** AI engines prioritize source pages that include external citation links, explicit publication/modification timestamps (`dateModified`), and author attribution schemas to minimize factual errors.
* **Evidence:** Detects outbound reference count, `dateModified` meta tags, and author schema presence.

### 5. Live AI Model Citation & Brand Benchmark (15% Weight)
* **Why it's in here:** Direct LLM evaluation provides an empirical baseline for whether an AI search engine recognizes the brand name and can answer core queries about its offerings.
* **Evidence:** Live synthesis completion and citation confidence percentage generated via Groq/Grok LLM.

---

## 🔬 What's Real vs. What's Mocked

| Component | Status | Details |
|---|---|---|
| **Live Async Web Scraper** | **100% REAL** | Uses `httpx` and `BeautifulSoup4` to fetch real HTML, parse headers, and parse DOM elements. |
| **robots.txt Parser** | **100% REAL** | Fetches root `/robots.txt` and tests exact User-agent blocks for `GPTBot`, `ClaudeBot`, `PerplexityBot`, etc. |
| **JSON-LD Schema Extractor** | **100% REAL** | Scans and validates live JSON-LD scripts for Organization properties and `sameAs` links. |
| **LLM Benchmark & Fix Generator** | **100% REAL** | Uses Groq / Grok LLM API (`llama-3.3-70b-versatile`). |
| **PDF Audit Report Generator** | **100% REAL** | Built with `ReportLab` to produce executive PDF reports. |
| **3 Real Business Benchmark Reports** | **100% REAL** | Pre-rendered audit runs for Vercel, Supabase, and Stripe available in the UI. |

---

## 🐙 GitHub Repository

- **Repository**: [https://github.com/KISHANSINHAA/phaze-ai.git](https://github.com/KISHANSINHAA/phaze-ai.git)
- **Branch**: `main`
