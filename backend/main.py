import os
import json
import logging
from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware

from backend.models import AuditRequest, AuditReport
from backend.auditor import run_geo_audit
from backend.pdf_generator import generate_pdf_report

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("geo_backend")

app = FastAPI(
    title="GEO Auditor API",
    description="Generative Engine Optimization (GEO) & AI Search Visibility Auditor API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

REPORTS_CACHE: dict = {}

SAMPLE_FILE = os.path.join(os.path.dirname(__file__), "..", "reports", "sample_reports.json")
if os.path.exists(SAMPLE_FILE):
    try:
        with open(SAMPLE_FILE, "r", encoding="utf-8") as f:
            samples = json.load(f)
            for s in samples:
                REPORTS_CACHE[s["report_id"]] = s
    except Exception as e:
        logger.error(f"Failed to load sample reports: {e}")

@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "service": "GEO Auditor Backend",
        "version": "1.0.0"
    }

@app.post("/api/audit", response_model=AuditReport, tags=["Auditing"])
async def create_audit(req: AuditRequest):
    if not req.url:
        raise HTTPException(status_code=400, detail="URL is required")

    try:
        report = await run_geo_audit(
            target_url=req.url,
            business_name=req.business_name or "",
            industry=req.industry or "",
            api_key=req.api_key
        )
        REPORTS_CACHE[report.report_id] = report.model_dump()
        return report
    except Exception as e:
        logger.error(f"Audit failed for {req.url}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Audit execution error: {str(e)}")

@app.get("/api/reports", tags=["Reports"])
async def list_reports():
    summaries = []
    for rid, rdata in REPORTS_CACHE.items():
        summaries.append({
            "report_id": rid,
            "business_name": rdata.get("business_name", "Unknown"),
            "target_url": rdata.get("target_url", ""),
            "overall_score": rdata.get("overall_score", 0.0),
            "visibility_grade": rdata.get("visibility_grade", "N/A"),
            "timestamp": rdata.get("timestamp", "")
        })
    return summaries

@app.get("/api/reports/{report_id}", tags=["Reports"])
async def get_report(report_id: str):
    if report_id not in REPORTS_CACHE:
        raise HTTPException(status_code=404, detail="Report not found")
    return REPORTS_CACHE[report_id]

@app.post("/api/export/pdf", tags=["Reports"])
async def export_pdf(report: AuditReport):
    try:
        pdf_bytes = generate_pdf_report(report)
        filename = f"GEO_Audit_{report.business_name.replace(' ', '_')}_{report.report_id}.pdf"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'}
        )
    except Exception as e:
        logger.error(f"PDF generation error: {e}")
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
