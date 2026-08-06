import uuid
from datetime import datetime, timezone
import json
import logging
from typing import Dict, Any, List

from backend.models import AuditReport, ScoreCategory, EvidenceItem, PrioritizedFix
from backend.scraper import ScrapeResult, scrape_target_website
from backend.llm_client import GEOLLMClient

logger = logging.getLogger(__name__)

AI_BOTS = ["GPTBot", "ClaudeBot", "PerplexityBot", "Google-Extended", "Bytespider", "CCBot"]

async def run_geo_audit(target_url: str, business_name: str = "", industry: str = "", api_key: str = None) -> AuditReport:
    scrape_res = await scrape_target_website(target_url)

    domain = scrape_res.domain or target_url.replace("https://", "").replace("http://", "").split("/")[0]

    if not business_name:
        if scrape_res.soup and scrape_res.soup.title and scrape_res.soup.title.string:
            title_text = scrape_res.soup.title.string.strip()
            business_name = title_text.split("|")[0].split("-")[0].split(":")[0].strip()
        if not business_name or len(business_name) > 30:
            business_name = domain.split(".")[0].capitalize()

    if not industry:
        industry = "Technology / Business Services"

    llm_client = GEOLLMClient(api_key=api_key)

    evidence_items: List[EvidenceItem] = []
    prioritized_fixes: List[PrioritizedFix] = []
    copy_paste_dict: Dict[str, str] = {}

    c1_score = 20.0
    blocked_bots = []
    robots_lower = scrape_res.robots_txt.lower()

    for bot in AI_BOTS:
        if f"user-agent: {bot.lower()}" in robots_lower:
            bot_idx = robots_lower.find(f"user-agent: {bot.lower()}")
            segment = robots_lower[bot_idx:bot_idx+200]
            if "disallow: /" in segment:
                blocked_bots.append(bot)

    if blocked_bots:
        c1_score -= len(blocked_bots) * 3.0
        evidence_items.append(EvidenceItem(
            check_id="C1_ROBOTS_BLOCKED",
            check_name="AI Crawler Access Restrictions",
            status="FAIL",
            score_earned=max(0.0, 20.0 - len(blocked_bots) * 3.0),
            max_score=20.0,
            summary=f"Blocked {len(blocked_bots)} major AI scrapers in robots.txt ({', '.join(blocked_bots)})",
            evidence_detail=f"Found explicit disallow rules targeting AI scrapers: {', '.join(blocked_bots)}.",
            exact_code_found="\n".join([f"User-agent: {b}\nDisallow: /" for b in blocked_bots]),
            expected_code="User-agent: GPTBot\nAllow: /\n\nUser-agent: ClaudeBot\nAllow: /",
            affected_page=f"https://{domain}/robots.txt"
        ))
        prioritized_fixes.append(PrioritizedFix(
            id=1,
            title="Unblock AI Crawlers in robots.txt",
            category="Crawl Accessibility",
            impact="HIGH",
            effort="LOW",
            priority_score=9.5,
            plain_explanation="AI search engines like ChatGPT and Claude send specialized web scrapers (GPTBot, ClaudeBot) to read your site. Right now, your robots.txt file blocks them, rendering your site invisible to real-time AI searches.",
            jargon_explained="robots.txt is a text file on your website that gives instructions to web crawlers about which pages they can or cannot visit.",
            copy_paste_fix=f"""# GEO Recommended robots.txt Allow rules for AI search engines
User-agent: GPTBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /
""",
            code_language="text"
        ))
    else:
        evidence_items.append(EvidenceItem(
            check_id="C1_ROBOTS_ACCESSIBLE",
            check_name="AI Crawler Access Restrictions",
            status="PASS",
            score_earned=20.0,
            max_score=20.0,
            summary="All major AI crawlers (GPTBot, ClaudeBot, PerplexityBot) are allowed access.",
            evidence_detail="No restrictive User-agent directives blocking AI search bots were detected in robots.txt.",
            exact_code_found=scrape_res.robots_txt[:200] if scrape_res.robots_txt else "No robots.txt restriction found",
            expected_code="User-agent: GPTBot\nAllow: /",
            affected_page=f"https://{domain}/robots.txt"
        ))

    c1_score = max(0.0, c1_score)

    c2_score = 0.0
    json_ld_count = len(scrape_res.json_ld_blocks)
    has_org = False
    has_sameas = False

    org_types = ["Organization", "LocalBusiness", "Corporation", "SoftwareApplication", "Product"]

    for block in scrape_res.json_ld_blocks:
        b_type = block.get("@type", "")
        if isinstance(b_type, list):
            b_type = " ".join(b_type)
        
        if any(t in str(b_type) for t in org_types):
            has_org = True
            c2_score += 10.0
            if block.get("sameAs"):
                has_sameas = True
                c2_score += 5.0
            if block.get("@id"):
                c2_score += 5.0
            if block.get("logo") or block.get("image"):
                c2_score += 5.0

    c2_score = min(25.0, c2_score)

    if not has_org:
        evidence_items.append(EvidenceItem(
            check_id="C2_MISSING_SCHEMA",
            check_name="Schema.org Entity Definitions",
            status="FAIL",
            score_earned=0.0,
            max_score=25.0,
            summary="Missing structured JSON-LD Organization schema on key pages.",
            evidence_detail="No valid JSON-LD Organization or Product entity was found.",
            exact_code_found="No JSON-LD Organization script detected.",
            expected_code='<script type="application/ld+json">\n{"@context": "https://schema.org", "@type": "Organization", "name": "' + business_name + '", "url": "https://' + domain + '"}\n</script>',
            affected_page=target_url
        ))
    elif not has_sameas:
        evidence_items.append(EvidenceItem(
            check_id="C2_MISSING_SAMEAS",
            check_name="Knowledge Graph Entity Anchors (sameAs)",
            status="WARNING",
            score_earned=c2_score,
            max_score=25.0,
            summary="Organization schema exists but lacks 'sameAs' entity links.",
            evidence_detail="The 'sameAs' property links your site to authority hubs like Wikidata, Wikipedia, and LinkedIn.",
            exact_code_found=json.dumps(scrape_res.json_ld_blocks[0], indent=2)[:300] if scrape_res.json_ld_blocks else "Missing sameAs array",
            expected_code=f'"sameAs": ["https://www.wikidata.org/wiki/...", "https://www.linkedin.com/company/{business_name.lower()}"]',
            affected_page=target_url
        ))
    else:
        evidence_items.append(EvidenceItem(
            check_id="C2_SCHEMA_PASS",
            check_name="Schema.org Entity Definitions",
            status="PASS",
            score_earned=25.0,
            max_score=25.0,
            summary="Valid JSON-LD Organization schema detected.",
            evidence_detail=f"Found {json_ld_count} JSON-LD script blocks with valid Organization attributes and sameAs links.",
            exact_code_found=json.dumps(scrape_res.json_ld_blocks[0], indent=2)[:300],
            expected_code="Valid JSON-LD schema",
            affected_page=target_url
        ))

    custom_schema_fix = await llm_client.generate_custom_schema(
        business_name=business_name,
        domain=domain,
        industry=industry,
        description=scrape_res.meta_tags.get("description", f"{business_name} provides products and services for {industry}.")
    )
    copy_paste_dict["json_ld_schema"] = custom_schema_fix

    if not has_org or not has_sameas:
        prioritized_fixes.append(PrioritizedFix(
            id=2,
            title="Deploy Complete JSON-LD Organization Schema",
            category="Structured Data & Entity Clarity",
            impact="HIGH",
            effort="LOW",
            priority_score=9.0,
            plain_explanation="AI models rely on standardized JSON code (JSON-LD) in your site header to understand who you are.",
            jargon_explained="JSON-LD is a lightweight machine-readable code format that embeds structured data into HTML.",
            copy_paste_fix=custom_schema_fix,
            code_language="html"
        ))

    c3_score = 0.0
    h1_count = len(scrape_res.headings["h1"])
    h2_count = len(scrape_res.headings["h2"])
    def_p_count = len(scrape_res.definition_paragraphs)
    table_count = scrape_res.tables_count
    list_count = scrape_res.bullet_lists_count

    if h1_count == 1:
        c3_score += 7.0
    elif h1_count > 1:
        c3_score += 3.0

    if h2_count >= 2:
        c3_score += 6.0
    elif h2_count == 1:
        c3_score += 3.0

    if def_p_count >= 2:
        c3_score += 7.0
    elif def_p_count == 1:
        c3_score += 4.0

    if table_count >= 1 or list_count >= 2:
        c3_score += 5.0

    c3_score = min(25.0, c3_score)

    if def_p_count < 2 or h1_count != 1:
        evidence_items.append(EvidenceItem(
            check_id="C3_RAG_STRUCTURE",
            check_name="RAG Direct Answer & Chunk Readiness",
            status="WARNING" if c3_score >= 15 else "FAIL",
            score_earned=c3_score,
            max_score=25.0,
            summary=f"Found {def_p_count} concise definition paragraphs and {h1_count} H1 tags.",
            evidence_detail="RAG chunking algorithms pull 200-400 word vector blocks. Pages require clear single H1 headings and concise definition sentences (<30 words).",
            exact_code_found=f"H1 Tags: {scrape_res.headings['h1'][:2]}\nH2 Tags: {len(scrape_res.headings['h2'])}\nDefinition Paragraphs found: {def_p_count}",
            expected_code="<h1 id='overview'>Product Overview</h1>\n<p><strong>[Company Name]</strong> is a platform that enables...</p>",
            affected_page=target_url
        ))

        faq_snippet = f"""<!-- Recommended Direct Answer FAQ Format for AI RAG Extraction -->
<section id="faq-section" itemscope itemtype="https://schema.org/FAQPage">
  <div itemscope itemprop="mainEntity" itemtype="https://schema.org/Question">
    <h3 itemprop="name">What is {business_name}?</h3>
    <div itemscope itemprop="acceptedAnswer" itemtype="https://schema.org/Answer">
      <p itemprop="text"><strong>{business_name}</strong> is a specialized platform designed for {industry}.</p>
    </div>
  </div>
</section>"""
        copy_paste_dict["rag_faq_template"] = faq_snippet

        prioritized_fixes.append(PrioritizedFix(
            id=3,
            title="Add RAG-Optimized Direct Answer Definition Block",
            category="Content & RAG Extraction",
            impact="HIGH",
            effort="LOW",
            priority_score=8.5,
            plain_explanation="AI search tools look for short, declarative sentences right after headings to answer user queries directly.",
            jargon_explained="RAG (Retrieval-Augmented Generation) is the technical process AI models use to search live web pages.",
            copy_paste_fix=faq_snippet,
            code_language="html"
        ))
    else:
        evidence_items.append(EvidenceItem(
            check_id="C3_RAG_PASS",
            check_name="RAG Direct Answer & Chunk Readiness",
            status="PASS",
            score_earned=25.0,
            max_score=25.0,
            summary="Content layout is highly optimized for AI vector chunking.",
            evidence_detail=f"Page features clean single H1 hierarchy, {def_p_count} concise definition sentences, and {list_count} structured lists.",
            exact_code_found=f"H1: {scrape_res.headings['h1'][0] if scrape_res.headings['h1'] else ''}",
            expected_code="Clean structural hierarchy",
            affected_page=target_url
        ))

    c4_score = 0.0
    has_ssl = scrape_res.target_url.startswith("https://")
    outbound_count = len(scrape_res.outbound_links)
    has_dates = len(scrape_res.date_signals) > 0
    has_author = len(scrape_res.author_signals) > 0

    if has_ssl:
        c4_score += 5.0
    if outbound_count >= 1:
        c4_score += 4.0
    if has_dates:
        c4_score += 3.0
    if has_author:
        c4_score += 3.0

    c4_score = min(15.0, c4_score)

    evidence_items.append(EvidenceItem(
        check_id="C4_EEAT_SIGNALS",
        check_name="E-E-A-T & Authority Anchor Signals",
        status="PASS" if c4_score >= 10 else "WARNING",
        score_earned=c4_score,
        max_score=15.0,
        summary=f"E-E-A-T Score: {c4_score}/15. Found SSL={has_ssl}, Outbound Links={outbound_count}.",
        evidence_detail="AI engines favor source pages that cite external references, feature verified author bios, and specify updated dates.",
        exact_code_found=f"Outbound links: {outbound_count}\nDate tags: {scrape_res.date_signals[:2]}",
        expected_code='<meta property="article:modified_time" content="2026-01-15T09:00:00Z" />',
        affected_page=target_url
    ))

    llm_bench = await llm_client.benchmark_llm_brand_visibility(
        business_name=business_name,
        domain=domain,
        industry=industry
    )

    conf = float(llm_bench.get("citation_confidence", 60.0))
    c5_score = round((conf / 100.0) * 15.0, 1)

    evidence_items.append(EvidenceItem(
        check_id="C5_LLM_BENCHMARK",
        check_name="Live AI Model Brand & Citation Benchmark",
        status="PASS" if c5_score >= 11 else "WARNING",
        score_earned=c5_score,
        max_score=15.0,
        summary=f"Live AI Citation Confidence: {conf}%. LLM Brand Recognition: {llm_bench.get('brand_recognized', True)}.",
        evidence_detail=f"Live LLM Evaluation Summary: \"{llm_bench.get('ai_summary', '')}\"",
        exact_code_found=json.dumps(llm_bench, indent=2),
        expected_code="Citation Confidence > 85%",
        affected_page=f"AI Search Engine Context ({domain})"
    ))

    overall_score = round(c1_score + c2_score + c3_score + c4_score + c5_score, 1)

    if overall_score >= 90:
        grade = "A+"
    elif overall_score >= 80:
        grade = "A"
    elif overall_score >= 70:
        grade = "B"
    elif overall_score >= 60:
        grade = "C"
    elif overall_score >= 50:
        grade = "D"
    else:
        grade = "F"

    categories = [
        ScoreCategory(
            name="AI Bot Crawl Accessibility",
            score=round(c1_score, 1),
            max_score=20.0,
            weight_percentage=20.0,
            summary="Measures whether robots.txt or meta headers block AI bots (GPTBot, ClaudeBot, PerplexityBot)."
        ),
        ScoreCategory(
            name="Structured Data & Entity Clarity",
            score=round(c2_score, 1),
            max_score=25.0,
            weight_percentage=25.0,
            summary="Measures JSON-LD Organization schema presence, @id anchors, and sameAs Knowledge Graph links."
        ),
        ScoreCategory(
            name="RAG Direct Answer & Chunk Readiness",
            score=round(c3_score, 1),
            max_score=25.0,
            weight_percentage=25.0,
            summary="Measures heading hierarchy, <30 word concise definitions, and table/list density for RAG vector extraction."
        ),
        ScoreCategory(
            name="E-E-A-T & Authority Signals",
            score=round(c4_score, 1),
            max_score=15.0,
            weight_percentage=15.0,
            summary="Measures SSL, outbound citation anchors, author schemas, and dateModified update signals."
        ),
        ScoreCategory(
            name="Live AI Model Citation Benchmark",
            score=round(c5_score, 1),
            max_score=15.0,
            weight_percentage=15.0,
            summary="Direct evaluation via Groq/Grok LLM testing brand synthesis and citation confidence."
        )
    ]

    report = AuditReport(
        report_id=str(uuid.uuid4())[:8],
        timestamp=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        target_url=target_url,
        business_name=business_name,
        industry=industry,
        overall_score=overall_score,
        visibility_grade=grade,
        categories=categories,
        evidence=evidence_items,
        prioritized_fixes=prioritized_fixes,
        llm_benchmark=llm_bench,
        copy_paste_ready=copy_paste_dict
    )

    return report
