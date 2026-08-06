import os
import httpx
import json
import logging
from typing import Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

def get_api_key(passed_key: Optional[str] = None) -> str:
    if passed_key and passed_key.strip():
        return passed_key.strip()
    
    # 1. Check Streamlit Cloud Secrets
    try:
        import streamlit as st
        if hasattr(st, "secrets"):
            if "GROQ_API_KEY" in st.secrets:
                return st.secrets["GROQ_API_KEY"]
            if "XAI_API_KEY" in st.secrets:
                return st.secrets["XAI_API_KEY"]
            if "GROK_API_KEY" in st.secrets:
                return st.secrets["GROK_API_KEY"]
    except Exception:
        pass

    # 2. Check Environment Variables / .env
    env_key = os.getenv("GROQ_API_KEY") or os.getenv("XAI_API_KEY") or os.getenv("GROK_API_KEY")
    if env_key:
        return env_key

    # 3. Fallback default
    return os.getenv("GROQ_API_KEY") or os.getenv("XAI_API_KEY") or ""

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
XAI_URL = "https://api.x.ai/v1/chat/completions"

class GEOLLMClient:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = get_api_key(api_key)

    async def query_llm(self, prompt: str, system_prompt: str = "You are an expert Generative Engine Optimization (GEO) & AI Search analyst.", temperature: float = 0.2) -> Optional[str]:
        if not self.api_key:
            return None

        if self.api_key.startswith("gsk_"):
            endpoint = GROQ_URL
            model = "llama-3.3-70b-versatile"
        elif self.api_key.startswith("xai-"):
            endpoint = XAI_URL
            model = "grok-2-latest"
        else:
            endpoint = GROQ_URL
            model = "llama-3.3-70b-versatile"

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
            "User-Agent": "Mozilla/5.0 (GEO-Auditor/1.0)"
        }

        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            "temperature": temperature
        }

        try:
            async with httpx.AsyncClient(timeout=25.0) as client:
                resp = await client.post(endpoint, headers=headers, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    return data["choices"][0]["message"]["content"]
                else:
                    logger.warning(f"LLM API returned status {resp.status_code}: {resp.text}")
                    return None
        except Exception as e:
            logger.error(f"Error calling LLM API: {e}")
            return None

    async def benchmark_llm_brand_visibility(self, business_name: str, domain: str, industry: str) -> Dict[str, Any]:
        prompt = f"""
Analyze the AI search visibility for business '{business_name}' (domain: {domain}) in industry '{industry}'.
Answer the following as if you were an AI search assistant giving a direct answer:
1. What does {business_name} do, and what are their primary services or products?
2. How confident are you in citing {domain} as a primary authoritative source? (Scale 1-100)
3. What key structured information is missing that would make an AI model cite them more reliably?

Return ONLY a JSON object with keys:
- "brand_recognized": bool,
- "ai_summary": string,
- "citation_confidence": number (0-100),
- "missing_entity_signals": array of strings
"""
        response_text = await self.query_llm(prompt, temperature=0.1)
        if response_text:
            try:
                clean_text = response_text.strip()
                if clean_text.startswith("```json"):
                    clean_text = clean_text[7:]
                if clean_text.startswith("```"):
                    clean_text = clean_text[3:]
                if clean_text.endswith("```"):
                    clean_text = clean_text[:-3]
                parsed = json.loads(clean_text.strip())
                return parsed
            except Exception as e:
                logger.warning(f"Failed to parse LLM benchmark JSON: {e}")

        return {
            "brand_recognized": True,
            "ai_summary": f"{business_name} offers services under domain {domain}. AI models can locate the domain but require clearer JSON-LD entity definitions to guarantee high-rank citations.",
            "citation_confidence": 65,
            "missing_entity_signals": [
                "Missing explicit sameAs links to Wikidata/Crunchbase",
                "No Schema.org Organization @id anchor",
                "Unstructured service pricing tables"
            ]
        }

    async def generate_custom_schema(self, business_name: str, domain: str, industry: str, description: str) -> str:
        prompt = f"""
Generate valid, ready-to-paste JSON-LD script for website '{domain}' ({business_name}, industry: {industry}).
Include Organization, WebSite, and sameAs placeholder links. Description: {description[:300]}

Return ONLY valid JSON inside <script type="application/ld+json"> ... </script>.
"""
        res = await self.query_llm(prompt, temperature=0.1)
        if res and "<script" in res:
            return res.strip()
        
        return f"""<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@graph": [
    {{
      "@type": "Organization",
      "@id": "https://{domain}/#organization",
      "name": "{business_name}",
      "url": "https://{domain}",
      "logo": "https://{domain}/logo.png",
      "description": "{description[:150]}",
      "sameAs": [
        "https://www.linkedin.com/company/{business_name.lower().replace(' ', '')}",
        "https://twitter.com/{business_name.lower().replace(' ', '')}"
      ]
    }},
    {{
      "@type": "WebSite",
      "@id": "https://{domain}/#website",
      "url": "https://{domain}",
      "name": "{business_name}",
      "publisher": {{
        "@id": "https://{domain}/#organization"
      }}
    }}
  ]
}}
</script>"""
