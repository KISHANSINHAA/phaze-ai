# ⚡ GEO Auditor (Generative Engine Optimization Auditor)

> **Role:** Product Developer (AI Products) Take-Home Solution | **Company:** Phaze AI  
> **Built with:** FastAPI Backend, Streamlit UI, Groq / Grok LLM API (`llama-3.3-70b-versatile`), BeautifulSoup4, ReportLab PDF Engine.

---

## 📁 Project Structure

```
GEO_task/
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
├── reports/
│   └── sample_reports.json # Pre-rendered audit reports for 3 real businesses
├── GEO_Auditor_Hiring_Task.pdf # Original task document
├── README.md               # Complete documentation & architectural defense
└── requirements.txt        # Python dependencies
```

---

## 🚀 How to Run

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start FastAPI Backend (Terminal 1)
```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

### 3. Launch Streamlit UI (Terminal 2)
```bash
python -m streamlit run frontend/app.py --server.port 8502
```

Open **http://localhost:8502** in your browser.

> 🔑 **API Key Note:** Enter your Groq (`gsk_...`) or xAI Grok (`xai-...`) API key in the `.env` file or in the Streamlit sidebar input.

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

## ✂️ What We Chose to Cut and Why (Scope Decisions)

| Omitted Feature | Reason for Cutting |
|---|---|
| **User Accounts / Auth / Billing** | Explicitly asked to skip. Adds zero product value to the audit report quality. |
| **Database (PostgreSQL / SQLite)** | Audit reports are generated dynamically and saved in lightweight JSON cache (`reports/sample_reports.json`). A database would introduce unnecessary setup overhead for reviewers. |
| **Surface-Level Keyword Density Scrapers** | TF-IDF and keyword frequency checks are obsolete in semantic AI vector search. |
| **Mobile Responsiveness / Full CSS Frameworks** | The task rubric explicitly notes "Mobile responsiveness — not graded". Streamlit + custom CSS delivers a clean desktop experience. |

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

## 🔮 What We'd Build Next With Another Week

1. **Perplexity / ChatGPT Multi-LLM Live Citation Testing**: Run automated queries across multiple LLM endpoints (Perplexity API, OpenAI, Claude API) to display a side-by-side matrix of how each engine cites the brand.
2. **Automated GitHub / CMS Pull Request Generator**: Auto-generate a Git commit or WordPress plugin patch that injects the JSON-LD schema and updates `robots.txt` automatically.
3. **Competitive GEO Benchmarking**: Compare target business against top 3 competitors in AI search citation share.
