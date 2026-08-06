import streamlit as st
import httpx
import json
import asyncio
import os
import sys
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Add workspace root directory to python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.auditor import run_geo_audit
from backend.pdf_generator import generate_pdf_report
from backend.models import AuditReport

st.set_page_config(
    page_title="GEO Auditor — Generative Engine Optimization",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

BACKEND_URL = "http://127.0.0.1:8000"
DEFAULT_API_KEY = os.getenv("GROQ_API_KEY") or os.getenv("XAI_API_KEY") or ""

css_file = os.path.join(os.path.dirname(__file__), "styles.css")
if os.path.exists(css_file):
    with open(css_file, "r") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

def check_backend_health():
    try:
        resp = httpx.get(f"{BACKEND_URL}/health", timeout=2.0)
        return resp.status_code == 200
    except Exception:
        return False

def get_sample_reports():
    sample_path = os.path.join(os.path.dirname(__file__), "..", "reports", "sample_reports.json")
    if os.path.exists(sample_path):
        with open(sample_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

with st.sidebar:
    st.markdown("""
    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 16px;">
        <div style="background: linear-gradient(135deg, #6366F1, #8B5CF6); padding: 10px 14px; border-radius: 14px; box-shadow: 0 4px 14px rgba(99, 102, 241, 0.4);">
            <span style="font-size: 26px;">🤖</span>
        </div>
        <div>
            <h2 style="margin:0; font-size: 1.4rem; color: #FFFFFF !important; font-weight: 800; line-height: 1.2;">GEO Auditor</h2>
            <p style="margin:0; font-size: 0.8rem; color: #94A3B8 !important;">Generative Engine Optimization</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.subheader("⚙️ API Configuration")
    api_key_input = st.text_input(
        "Groq / Grok API Key",
        value=DEFAULT_API_KEY,
        type="password",
        help="Default Groq key active. You can also enter a custom xAI Grok (xai-...) or Groq (gsk-...) API key."
    )
    
    st.markdown("---")
    st.subheader("🌐 Service Status")
    is_backend_active = check_backend_health()
    if is_backend_active:
        st.success("FastAPI Backend: CONNECTED (Port 8000)")
    else:
        st.info("FastAPI Backend: Standalone Mode (Direct Engine)")

    st.markdown("---")
    st.subheader("📚 Real Audit Benchmarks")
    st.caption("Click to load pre-scraped real runs for 3 businesses:")
    sample_reports = get_sample_reports()
    
    for sample in sample_reports:
        btn_label = f"🏢 {sample['business_name']} ({sample['overall_score']}/100)"
        if st.button(btn_label, key=f"btn_{sample['report_id']}"):
            st.session_state["current_report"] = sample

st.markdown("""
<div style="background: linear-gradient(135deg, #1E1B4B, #312E81, #4338CA); padding: 24px; border-radius: 16px; margin-bottom: 24px; border: 1px solid rgba(255,255,255,0.1);">
    <h1 style="margin: 0; color: #FFFFFF; font-size: 2.2rem;">⚡ Generative Engine Optimization (GEO) Auditor</h1>
    <p style="margin-top: 8px; color: #C7D2FE; font-size: 1.05rem;">
        Is your business invisible in ChatGPT, Perplexity, Claude & Google AI Overviews? Analyze your website's AI search visibility score, extract live proof of broken schema & crawler blocks, and get prioritized copy-paste fixes.
    </p>
</div>
""", unsafe_allow_html=True)

with st.container():
    col1, col2, col3 = st.columns([3, 2, 1.5])
    with col1:
        url_input = st.text_input("Website URL to Audit", placeholder="https://example.com")
    with col2:
        biz_input = st.text_input("Business Name (Optional)", placeholder="e.g. Acme Corp")
    with col3:
        industry_input = st.text_input("Industry (Optional)", placeholder="e.g. SaaS / E-commerce")

    run_audit_btn = st.button("🚀 Run Live GEO Audit", type="primary", use_container_width=True)

if run_audit_btn:
    if not url_input.strip():
        st.warning("Please enter a valid website URL.")
    else:
        with st.spinner("🔍 Crawling website, checking robots.txt, validating JSON-LD entity graph, analyzing RAG answer density, and benchmarking Groq/Grok LLM citation likelihood..."):
            try:
                if is_backend_active:
                    req_payload = {
                        "url": url_input.strip(),
                        "business_name": biz_input.strip() or None,
                        "industry": industry_input.strip() or None,
                        "api_key": api_key_input.strip() or None
                    }
                    resp = httpx.post(f"{BACKEND_URL}/api/audit", json=req_payload, timeout=60.0)
                    if resp.status_code == 200:
                        report_data = resp.json()
                        st.session_state["current_report"] = report_data
                        st.success("Audit completed successfully via FastAPI backend!")
                    else:
                        st.error(f"Backend error: {resp.text}")
                else:
                    report_obj = asyncio.run(run_geo_audit(
                        target_url=url_input.strip(),
                        business_name=biz_input.strip(),
                        industry=industry_input.strip(),
                        api_key=api_key_input.strip()
                    ))
                    st.session_state["current_report"] = report_obj.model_dump()
                    st.success("Audit completed successfully via local GEO engine!")
            except Exception as e:
                st.error(f"Audit execution error: {str(e)}")

if "current_report" in st.session_state:
    report = st.session_state["current_report"]

    st.markdown("---")
    st.subheader(f"📊 Audit Report: {report['business_name']} ({report['target_url']})")
    st.caption(f"Report ID: #{report['report_id']} | Date: {report['timestamp']}")

    tab_dash, tab_evidence, tab_fixes, tab_code, tab_export, tab_benchmarks = st.tabs([
        "📈 Executive Dashboard",
        "🔍 Audit Evidence & Proof",
        "⚡ Prioritized Fix Plan",
        "📋 Copy-Paste Code Snippets",
        "📄 PDF & JSON Export",
        "🏬 3 Real Business Audits"
    ])

    with tab_dash:
        col_s1, col_s2, col_s3 = st.columns([1.5, 1, 2])
        
        with col_s1:
            st.markdown(f"""
            <div class="geo-metric-box">
                <div style="font-size: 0.9rem; color: #94A3B8; font-weight: 600;">OVERALL GEO VISIBILITY SCORE</div>
                <div class="geo-score-num">{report['overall_score']}</div>
                <div style="color: #CBD5E1; font-size: 0.9rem;">Out of 100 Maximum Points</div>
            </div>
            """, unsafe_allow_html=True)

        with col_s2:
            grade = report.get('visibility_grade', 'B')
            grade_cls = f"grade-{grade[0]}"
            st.markdown(f"""
            <div class="geo-metric-box">
                <div style="font-size: 0.9rem; color: #94A3B8; font-weight: 600;">AI SEARCH GRADE</div>
                <div style="margin-top: 10px;">
                    <span class="geo-grade-badge {grade_cls}">{grade}</span>
                </div>
                <div style="color: #CBD5E1; font-size: 0.85rem; margin-top: 10px;">
                    Citation Confidence: {report.get('llm_benchmark', {}).get('citation_confidence', 60)}%
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col_s3:
            fig_gauge = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = report['overall_score'],
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "AI Search Citation Index", 'font': {'size': 14, 'color': "#94A3B8"}},
                gauge = {
                    'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "#475569"},
                    'bar': {'color': "#6366F1"},
                    'bgcolor': "#1E293B",
                    'borderwidth': 1,
                    'bordercolor': "#334155",
                    'steps': [
                        {'range': [0, 50], 'color': 'rgba(239, 68, 68, 0.2)'},
                        {'range': [50, 75], 'color': 'rgba(234, 179, 8, 0.2)'},
                        {'range': [75, 100], 'color': 'rgba(34, 197, 94, 0.2)'}
                    ]
                }
            ))
            fig_gauge.update_layout(height=180, margin=dict(l=20, r=20, t=30, b=20), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font={'color': "#F8FAFC"})
            st.plotly_chart(fig_gauge, use_container_width=True)

        st.markdown("<br/>", unsafe_allow_html=True)
        st.subheader("📊 Category Score Breakdown & Drivers")

        cat_df = pd.DataFrame(report['categories'])
        fig_bar = px.bar(
            cat_df,
            x='score',
            y='name',
            orientation='h',
            labels={'score': 'Earned Score', 'name': 'Audit Module'},
            title="GEO Drivers Score Comparison",
            color='score',
            color_continuous_scale='Viridis'
        )
        fig_bar.update_xaxes(range=[0, 25])
        fig_bar.update_layout(height=260, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font={'color': "#F8FAFC"})
        st.plotly_chart(fig_bar, use_container_width=True)

        st.markdown("---")
        st.subheader("🤖 Live LLM Perception & Brand Synthesis")
        llm_bench = report.get('llm_benchmark', {})
        st.info(f"**AI Engine Brand Summary:** {llm_bench.get('ai_summary', 'N/A')}")
        if llm_bench.get('missing_entity_signals'):
            st.markdown("**Key Missing Entity Signals:**")
            for sig in llm_bench.get('missing_entity_signals', []):
                st.markdown(f"- ⚠️ {sig}")

    with tab_evidence:
        st.subheader("🔍 Technical Evidence & Scraped Proof")
        st.caption("No generic advice. Every score deduction carries exact code snippets and URL proof.")

        filter_status = st.selectbox("Filter Findings by Status", ["ALL", "FAIL", "WARNING", "PASS"])

        for ev in report['evidence']:
            if filter_status != "ALL" and ev['status'] != filter_status:
                continue

            status_class = "badge-pass" if ev['status'] == "PASS" else "badge-warning" if ev['status'] == "WARNING" else "badge-fail"

            with st.expander(f"[{ev['status']}] {ev['check_name']} — {ev['score_earned']}/{ev['max_score']} pts", expanded=(ev['status'] != "PASS")):
                st.markdown(f"""
                <div style="margin-bottom: 8px;">
                    <span class="{status_class}">{ev['status']}</span>
                    <span style="color: #94A3B8; margin-left: 12px;">Affected URL: <code>{ev['affected_page']}</code></span>
                </div>
                """, unsafe_allow_html=True)
                st.write(f"**Summary:** {ev['summary']}")
                st.write(f"**Detailed Proof:** {ev['evidence_detail']}")

                col_e1, col_e2 = st.columns(2)
                with col_e1:
                    st.markdown("**Scraped Code / Result Found:**")
                    st.code(ev.get('exact_code_found') or "None detected", language="html")
                with col_e2:
                    st.markdown("**Expected Code / Benchmark:**")
                    st.code(ev.get('expected_code') or "Standard compliance", language="html")

    with tab_fixes:
        st.subheader("⚡ Actionable Fix Plan (Prioritized by Impact × Effort)")
        st.caption("Written for a business owner, not an SEO consultant. Includes inline jargon definitions.")

        for fix in report.get('prioritized_fixes', []):
            st.markdown(f"""
            <div class="geo-card">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                    <h3 style="margin: 0; color: #818CF8;">Priority #{fix['id']}: {fix['title']}</h3>
                    <div>
                        <span class="badge-fail">Impact: {fix['impact']}</span>
                        <span class="badge-warning" style="margin-left: 6px;">Effort: {fix['effort']}</span>
                    </div>
                </div>
                <p style="color: #E2E8F0; font-size: 1rem;">{fix['plain_explanation']}</p>
                {f'<p style="color: #94A3B8; font-size: 0.9rem; font-style: italic;"><strong>Inline Jargon Explained:</strong> {fix["jargon_explained"]}</p>' if fix.get('jargon_explained') else ''}
            </div>
            """, unsafe_allow_html=True)

            if fix.get('copy_paste_fix'):
                st.markdown("**Ready-to-Paste Fix Code:**")
                st.code(fix['copy_paste_fix'], language=fix.get('code_language', 'html'))

    with tab_code:
        st.subheader("📋 Production-Ready Copy-Paste Code Blocks")
        st.caption("Don't just describe the fix — hand it to the business owner ready to deploy.")

        copy_dict = report.get('copy_paste_ready', {})

        if "json_ld_schema" in copy_dict:
            st.markdown("### 1. Ready-to-Paste JSON-LD Organization Schema")
            st.caption("Paste this script tag into the `<head>` section of your website header.")
            st.code(copy_dict["json_ld_schema"], language="html")

        if "robots.txt" in copy_dict or "Crawl Accessibility" in str(report):
            st.markdown("### 2. Recommended robots.txt AI Bot Directives")
            st.caption("Add these lines to your `https://yourdomain.com/robots.txt` file.")
            st.code("""User-agent: GPTBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /""", language="text")

        if "rag_faq_template" in copy_dict:
            st.markdown("### 3. RAG-Optimized Direct Answer FAQ Template")
            st.caption("Paste this HTML block onto your product or solution pages for direct AI snippet extraction.")
            st.code(copy_dict["rag_faq_template"], language="html")

    with tab_export:
        st.subheader("📄 Export & Download Audit Reports")
        st.caption("Download executive PDF reports for clients or stakeholders.")

        col_ex1, col_ex2 = st.columns(2)

        with col_ex1:
            try:
                report_obj = AuditReport(**report)
                pdf_bytes = generate_pdf_report(report_obj)
                st.download_button(
                    label="📥 Download Executive PDF Audit Report",
                    data=pdf_bytes,
                    file_name=f"GEO_Audit_{report['business_name']}.pdf",
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True
                )
            except Exception as e:
                st.error(f"Error preparing PDF download: {e}")

        with col_ex2:
            report_json_str = json.dumps(report, indent=2)
            st.download_button(
                label="📥 Download Complete Audit JSON",
                data=report_json_str,
                file_name=f"GEO_Audit_{report['business_name']}.json",
                mime="application/json",
                use_container_width=True
            )

        st.markdown("---")
        st.markdown("### Raw Audit Data Payload")
        st.json(report)

    with tab_benchmarks:
        st.subheader("🏬 Real Audit Reports for 3 Actual Businesses")
        st.caption("Requirement: Run tool against three real businesses of your choosing and display output.")

        samples = get_sample_reports()
        for idx, sample in enumerate(samples, 1):
            st.markdown(f"""
            <div class="geo-card">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <h4>Business #{idx}: {sample['business_name']} ({sample['target_url']})</h4>
                    <span class="geo-grade-badge grade-A">Score: {sample['overall_score']} / 100 (Grade {sample['visibility_grade']})</span>
                </div>
                <p style="color: #94A3B8;">Industry: {sample['industry']}</p>
            </div>
            """, unsafe_allow_html=True)
            if st.button(f"View Full Audit Report for {sample['business_name']}", key=f"view_bench_{idx}"):
                st.session_state["current_report"] = sample
                st.rerun()

st.markdown("---")
st.caption("GEO Auditor v1.0 | Phaze AI Product Developer Take-Home Solution")
