# from fastapi import APIRouter, HTTPException
# from pydantic import BaseModel
# from typing import List
# from app.services import ai
# from app.services.storage import db
# from bson import ObjectId

# router = APIRouter(prefix="/generate", tags=["generate"])

# # ---------- Request & Response Models ----------
# class GenerateRequest(BaseModel):
#     case_id: str
#     instructions: str | None = None
#     top_k: int | None = 3

# class GenerateResponse(BaseModel):
#     case_id: str
#     solutions: str
#     context_docs: List[str]  # Which docs were used


# # ---------- Endpoint ----------
# @router.post("/solutions", response_model=GenerateResponse)
# def generate_solutions(req: GenerateRequest):
#     """
#     Generate AI-powered settlement solutions for a case using uploaded documents.
#     """
#     col = db()
#     case_id = req.case_id

#     # 1. Verify case exists
#     case = col["cases"].find_one({"_id": ObjectId(case_id)})
#     if not case:
#         raise HTTPException(404, "Case not found.")

#     # 2. Fetch all uploaded docs for this case
#     files = list(col["fs.files"].find({"metadata.case_id": str(case_id)}))
#     if not files:
#         raise HTTPException(400, "No documents uploaded for this case.")

#     case_texts = [f.get("metadata", {}).get("extracted_text", "") for f in files if f.get("metadata", {}).get("extracted_text")]
#     if not case_texts:
#         raise HTTPException(400, "Uploaded documents do not contain text.")

#     # 3. Embed & rank top_k docs
#     embeddings = ai.embed_texts(case_texts)
#     query_emb = ai.embed_texts([req.instructions or "legal dispute resolution"])[0]
#     sims = [ai.cosine_similarity(query_emb, e) for e in embeddings]
#     top_k = req.top_k or 3
#     top_indices = sorted(range(len(sims)), key=lambda i: sims[i], reverse=True)[:top_k]

#     selected_docs = [case_texts[i] for i in top_indices]
#     context_text = "\n\n---\n\n".join(selected_docs)

#     # 4. Build AI prompt
#     prompt = f"""
# You are an expert legal mediator AI.
# Case ID: {case_id}

# Relevant Case Context (from uploaded docs):
# {context_text}

# Guidelines:
# - Propose at least 3 detailed settlement solutions.
# - Each solution must have a title.
# - Write 2–3 paragraphs explaining each idea.
# - Include pros and cons for both parties.
# - Suggest a recommended next step.
# - Use plain, human-readable English.
# - Format the response with Markdown.

# Instructions: {req.instructions or "None"}
#     """

#     # 5. Generate AI solution
#     try:
#         if ai.settings.AI_PROVIDER == "huggingface":
#             solutions_text = ai._hf_router_generate(prompt)
#         else:
#             solutions_text = ai.generate_text(prompt)
#     except Exception as e:
#         raise HTTPException(500, f"AI generation failed: {e}")

#     return GenerateResponse(case_id=case_id, solutions=solutions_text, context_docs=[f["filename"] for f in files])



# from fastapi import APIRouter, HTTPException
# from pydantic import BaseModel
# from typing import List
# from app.services import ai
# from app.services.storage import db
# from bson import ObjectId

# router = APIRouter(prefix="/generate", tags=["generate"])

# # ---------- Request & Response Models ----------
# class GenerateRequest(BaseModel):
#     case_id: str
#     instructions: str | None = None
#     top_k: int | None = 3

# class GenerateResponse(BaseModel):
#     case_id: str
#     solutions: str
#     context_docs: List[str]  # Which docs were used


# # ---------- Endpoint ----------
# @router.post("/solutions", response_model=GenerateResponse)
# def generate_solutions(req: GenerateRequest):
#     """
#     Generate AI-powered settlement solutions for a case using uploaded documents.
#     """
#     col = db()
#     case_id = req.case_id

#     # 1. Verify case exists
#     case = col["cases"].find_one({"_id": ObjectId(case_id)})
#     if not case:
#         raise HTTPException(404, "Case not found.")

#     # 2. Fetch all uploaded docs for this case
#     files = list(col["fs.files"].find({"metadata.case_id": str(case_id)}))
#     if not files:
#         raise HTTPException(400, "No documents uploaded for this case.")

#     case_texts = [
#         f.get("metadata", {}).get("extracted_text", "")
#         for f in files
#         if f.get("metadata", {}).get("extracted_text")
#     ]
#     if not case_texts:
#         raise HTTPException(400, "Uploaded documents do not contain text.")

#     # 3. Embed & rank top_k docs
#     embeddings = ai.embed_texts(case_texts)
#     query_emb = ai.embed_texts([req.instructions or "legal dispute resolution"])[0]
#     sims = [ai.cosine_similarity(query_emb, e) for e in embeddings]
#     top_k = req.top_k or 3
#     top_indices = sorted(range(len(sims)), key=lambda i: sims[i], reverse=True)[:top_k]

#     selected_docs = [case_texts[i] for i in top_indices]
#     context_text = "\n\n---\n\n".join(selected_docs)

#     # 4. Build AI prompt (improved structured version)
#     prompt = f"""
# You are an expert **legal mediator AI**. 
# Your task is to analyze the dispute described in the following documents and propose realistic settlement solutions. 
# You must stay strictly grounded in the evidence and contract clauses provided in the case documents.

# Case ID: {case_id}

# ### Relevant Case Context (from uploaded docs):
# {context_text}

# ### Output Guidelines:
# 1. **Dispute Summary**
#    - Provide a clear, neutral summary of the dispute (1–2 short paragraphs).
#    - Identify the Buyer’s strongest claims and the Seller’s strongest defenses.
#    - Reference exact contract clauses or evidence (do not invent or hallucinate).

# 2. **Settlement Options**
#    - Propose exactly **3 settlement solutions**.
#    - Each solution must include:
#      - **Title**
#      - **Explanation (2–3 paragraphs max)**
#      - **Pros and Cons for both Buyer and Seller**
#    - Ensure each solution is **mutually distinct** (not minor variations of the same idea).

# 3. **Final Recommendation**
#    - Choose one of the 3 options as the most balanced.
#    - Explain briefly why it is fair to both sides.
#    - Use plain, professional English — avoid jargon or unclear wording.

# ### Style Rules:
# - Keep writing **concise, precise, and professional** (like a mediator’s note).
# - Do not fabricate contract clauses or evidence. Only cite what exists in the provided documents.
# - Use Markdown for formatting (headings, bullet points).
# - Maximum length: 800 words.

# Instructions from user: {req.instructions or "None"}
#     """

#     # 5. Generate AI solution
#     try:
#         if ai.settings.AI_PROVIDER == "huggingface":
#             solutions_text = ai._hf_router_generate(prompt)
#         else:
#             solutions_text = ai.generate_text(prompt)
#     except Exception as e:
#         raise HTTPException(500, f"AI generation failed: {e}")

#     return GenerateResponse(
#         case_id=case_id,
#         solutions=solutions_text,
#         context_docs=[f["filename"] for f in files]
#     )

#-----------------------------------------------------
#Correct code -----------------------------------------------------

# from fastapi import APIRouter, HTTPException
# from pydantic import BaseModel
# from typing import List
# from app.services import ai
# from app.services.storage import db
# from bson import ObjectId

# router = APIRouter(prefix="/generate", tags=["generate"])

# # ---------- Request & Response Models ----------
# class GenerateRequest(BaseModel):
#     case_id: str
#     instructions: str | None = None
#     top_k: int | None = 3

# class GenerateResponse(BaseModel):
#     case_id: str
#     solutions: str
#     context_docs: List[str]  # Which docs were used


# # ---------- Endpoint ----------
# @router.post("/solutions", response_model=GenerateResponse)
# def generate_solutions(req: GenerateRequest):
#     """
#     Generate AI-powered settlement solutions for a case using uploaded documents.
#     Works for disputes of all types (tech companies, influencers, individuals, brands, etc.).
#     """
#     col = db()
#     case_id = req.case_id

#     # 1. Verify case exists
#     case = col["cases"].find_one({"_id": ObjectId(case_id)})
#     if not case:
#         raise HTTPException(404, "Case not found.")

#     # 2. Fetch all uploaded docs for this case
#     files = list(col["fs.files"].find({"metadata.case_id": str(case_id)}))
#     if not files:
#         raise HTTPException(400, "No documents uploaded for this case.")

#     case_texts = [
#         f.get("metadata", {}).get("extracted_text", "")
#         for f in files
#         if f.get("metadata", {}).get("extracted_text")
#     ]
#     if not case_texts:
#         raise HTTPException(400, "Uploaded documents do not contain text.")

#     # 3. Embed & rank top_k docs
#     embeddings = ai.embed_texts(case_texts)
#     query_emb = ai.embed_texts([req.instructions or "dispute resolution"])[0]
#     sims = [ai.cosine_similarity(query_emb, e) for e in embeddings]
#     top_k = req.top_k or 3
#     top_indices = sorted(range(len(sims)), key=lambda i: sims[i], reverse=True)[:top_k]

#     selected_docs = [case_texts[i] for i in top_indices]
#     context_text = "\n\n---\n\n".join(selected_docs)

#     # 4. Build AI prompt (generalized for all dispute types)
#     prompt = f"""
# You are an expert **legal mediator AI**. 
# Your task is to analyze disputes between two parties and propose fair, realistic settlement solutions. 
# The disputes may involve companies, individuals, influencers, customers, or brands. 
# Stay strictly grounded in the evidence and communications provided in the case documents. 
# Do not invent facts, numbers, or contract clauses.

# Case ID: {case_id}

# ### Case Context (from uploaded docs):
# {context_text}

# ### Output Format (must always follow exactly)

# ## Dispute Summary
# - Provide a neutral summary of the dispute (1–2 short paragraphs).
# - Identify each party’s strongest claims, defenses, or concerns.
# - Reference only the evidence or agreements provided in the case documents (contracts, emails, invoices, communications, etc.).
# - Do not invent facts or details.

# ## Party A Key Claims
# - List main claims with short supporting evidence.

# ## Party B Key Defenses
# - List main defenses or counterarguments with short supporting evidence.

# ## Settlement Options
# Propose exactly **3 distinct settlement options**.  
# For each option include:
# - **Title**
# - **Explanation (2–3 short paragraphs max)**
# - **Pros (Party A)**
# - **Cons (Party A)**
# - **Pros (Party B)**
# - **Cons (Party B)**

# Options should be **mutually different** (e.g., refund, repair, compensation, apology, partnership adjustment, future discount, contract modification, reputation management, etc.).

# ## Final Recommendation
# - Choose one of the 3 options as the most balanced.
# - Justify briefly why it is fair for both parties.
# - Use professional, plain English.
# - Keep the entire response under 800 words.

# Instructions from user: {req.instructions or "None"}
#     """

#     # 5. Generate AI solution
#     try:
#         if ai.settings.AI_PROVIDER == "huggingface":
#             solutions_text = ai._hf_router_generate(prompt)
#         else:
#             solutions_text = ai.generate_text(prompt)
#     except Exception as e:
#         raise HTTPException(500, f"AI generation failed: {e}")

#     return GenerateResponse(
#         case_id=case_id,
#         solutions=solutions_text,
#         context_docs=[f["filename"] for f in files]
#     )


#-----------------------------------------------------

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Tuple
from app.services import ai
from app.services.storage import db
from bson import ObjectId
import json
import re

router = APIRouter(prefix="/generate", tags=["generate"])

# ---------- Request & Response Models ----------
class GenerateRequest(BaseModel):
    case_id: str
    instructions: Optional[str] = None
    top_k: Optional[int] = 6  # raise default a bit to give the ranker more to chew on

class GenerateResponse(BaseModel):
    case_id: str
    solutions: str            # Markdown-rendered, human readable
    context_docs: List[str]   # files considered (by filename)


# ---------- Helpers ----------
def _safe_get_texts(files) -> Tuple[List[str], List[str], List[str]]:
    """
    Returns (all_texts, a_texts, b_texts) using metadata.party when available.
    """
    all_texts, a_texts, b_texts = [], [], []
    for f in files:
        md = f.get("metadata", {}) or {}
        txt = md.get("extracted_text", "")
        if not txt:
            continue
        all_texts.append(txt)
        party = (md.get("party") or md.get("Party") or md.get("PARTY") or "").strip()
        if party.upper() == "A":
            a_texts.append(txt)
        elif party.upper() == "B":
            b_texts.append(txt)
    return all_texts, a_texts, b_texts

def _rank_texts(query: str, texts: List[str], k: int) -> List[str]:
    if not texts:
        return []
    embs = ai.embed_texts(texts)
    q = ai.embed_texts([query])[0]
    sims = [ai.cosine_similarity(q, e) for e in embs]
    idx = sorted(range(len(sims)), key=lambda i: sims[i], reverse=True)[:max(1, k)]
    return [texts[i] for i in idx]

def _mk_context_block(label: str, docs: List[str]) -> str:
    if not docs:
        return f"### {label}\n(No documents found for this party.)\n"
    joined = "\n\n-----\n\n".join(docs)
    return f"### {label}\n{joined}\n"

def _force_json(s: str) -> dict:
    """
    Try to parse JSON from model output robustly; attempt repairs if needed.
    """
    # 1) direct parse
    try:
        return json.loads(s)
    except Exception:
        pass
    # 2) extract first {...last} block
    m = re.search(r"\{.*\}", s, flags=re.DOTALL)
    if m:
        try:
            return json.loads(m.group(0))
        except Exception:
            pass
    # 3) sanitize common trailing commas or smart quotes
    cleaned = s.replace("“", "\"").replace("”", "\"").replace("’", "'")
    cleaned = re.sub(r",\s*([}\]])", r"\1", cleaned)
    try:
        return json.loads(cleaned)
    except Exception as e:
        raise ValueError(f"Model returned non-JSON output and repair failed: {e}")

def _json_to_markdown(payload: dict) -> str:
    # Expect keys:
    # party_a_summary (str), party_b_summary (str),
    # anomalies (List[str]),
    # solutions (List[{title, reasoning, pros_party_a, cons_party_a, pros_party_b, cons_party_b}]) length==3,
    # recommendation (str)
    parts = []

    pa = payload.get("party_a_summary", "Unknown")
    pb = payload.get("party_b_summary", "Unknown")
    anomalies = payload.get("anomalies", [])
    solutions = payload.get("solutions", [])
    rec = payload.get("recommendation", "Unknown")

    parts.append("## 1. Party A Dispute Summary\n" + (pa or "Unknown"))
    parts.append("## 2. Party B Dispute Summary\n" + (pb or "Unknown"))

    parts.append("## 3. Document Anomalies")
    if isinstance(anomalies, list) and anomalies:
        parts.append("\n".join([f"- {a}" for a in anomalies]))
    else:
        parts.append("- No explicit anomalies detected or Unknown.")

    parts.append("## 4. Settlement Solutions (3 Best Options)")
    if isinstance(solutions, list) and solutions:
        for i, sol in enumerate(solutions, 1):
            title = sol.get("title", f"Option {i}")
            reasoning = sol.get("reasoning", "Reasoning: Unknown.")
            p_a = sol.get("pros_party_a", [])
            c_a = sol.get("cons_party_a", [])
            p_b = sol.get("pros_party_b", [])
            c_b = sol.get("cons_party_b", [])

            def bullets(label, arr):
                if isinstance(arr, list) and arr:
                    return f"**{label}**\n" + "\n".join([f"- {x}" for x in arr])
                return f"**{label}**\n- None specified."

            block = [
                f"### Option {i}: {title}",
                reasoning,
                bullets("Pros for Party A", p_a),
                bullets("Cons for Party A", c_a),
                bullets("Pros for Party B", p_b),
                bullets("Cons for Party B", c_b),
            ]
            parts.append("\n".join(block))
    else:
        parts.append("- No solutions returned.")

    parts.append("## 5. Final Recommendation\n" + (rec or "Unknown"))
    return "\n\n".join(parts)


# ---------- Endpoint ----------
@router.post("/solutions", response_model=GenerateResponse)
def generate_solutions(req: GenerateRequest):
    """
    Generate AI-powered settlement solutions for a case using uploaded documents.
    STRICT structure via JSON schema + robust parsing to prevent off-topic outputs.
    """
    col = db()
    case_id = req.case_id

    # 1) Verify case exists
    try:
        case = col["cases"].find_one({"_id": ObjectId(case_id)})
    except Exception:
        # if case_id is not a valid ObjectId, try direct string id
        case = col["cases"].find_one({"_id": case_id})
    if not case:
        raise HTTPException(404, "Case not found.")

    # 2) Fetch docs for case
    files = list(col["fs.files"].find({"metadata.case_id": str(case_id)}))
    if not files:
        raise HTTPException(400, "No documents uploaded for this case.")

    # Gather text + try party separation
    all_texts, a_texts, b_texts = _safe_get_texts(files)

    if not all_texts:
        raise HTTPException(400, "Uploaded documents do not contain text.")

    # 3) Retrieval: rank overall; also rank per-party if available
    top_k = int(req.top_k or 6)
    query = req.instructions or "dispute resolution; party A and party B summaries, anomalies, settlement options"

    top_all = _rank_texts(query, all_texts, top_k)
    top_a = _rank_texts(query, a_texts, max(1, top_k // 2)) if a_texts else []
    top_b = _rank_texts(query, b_texts, max(1, top_k // 2)) if b_texts else []

    # Construct labeled context to reduce cross-contamination
    context_sections = []
    if top_a:
        context_sections.append(_mk_context_block("Party A Documents", top_a))
    if top_b:
        context_sections.append(_mk_context_block("Party B Documents", top_b))
    # Always include an "All Docs" slice as backstop
    context_sections.append(_mk_context_block("Additional Case Documents (mixed)", top_all))

    context_text = "\n\n".join(context_sections)

    # 4) Strict JSON prompt with schema
    # NOTE: The model MUST respond with *only* JSON per schema. No prose, no markdown.
    prompt = f"""
You are a meticulous, neutral **legal mediator AI**. Analyze the case documents and produce a concise, grounded, and
fully-structured decision aid. If any detail is not present in the documents, write "Unknown" rather than guessing.

CASE CONTEXT (verbatim excerpts):
{context_text}

RESPONSE RULES (MANDATORY):
- Base every statement strictly on the Case Context above. Do NOT invent facts, dates, amounts, or parties.
- Do NOT include questions, advice to ask questions, formatting rules (like fonts/margins), or meta-comments.
- Do NOT include markdown, headings, or any text outside JSON.
- Keep each summary 1–2 short paragraphs (<= 150 words each).
- Provide EXACTLY 3 solutions. Each solution must include all required fields.
- Keep recommendation <= 120 words.
- If evidence is missing for a point, return "Unknown".

RETURN **ONLY** VALID JSON that conforms to this schema:

{{
  "party_a_summary": "string (<= 150 words, neutral, supported by Party A docs when available; else 'Unknown')",
  "party_b_summary": "string (<= 150 words, neutral, supported by Party B docs when available; else 'Unknown')",
  "anomalies": [
    "string", "string", "string"
  ],
  "solutions": [
    {{
      "title": "string",
      "reasoning": "string (2–3 sentences referencing fairness and any anomalies)",
      "pros_party_a": ["string", "string"],
      "cons_party_a": ["string"],
      "pros_party_b": ["string", "string"],
      "cons_party_b": ["string"]
    }},
    {{
      "title": "string",
      "reasoning": "string",
      "pros_party_a": ["string"],
      "cons_party_a": ["string"],
      "pros_party_b": ["string"],
      "cons_party_b": ["string"]
    }},
    {{
      "title": "string",
      "reasoning": "string",
      "pros_party_a": ["string"],
      "cons_party_a": ["string"],
      "pros_party_b": ["string"],
      "cons_party_b": ["string"]
    }}
  ],
  "recommendation": "string (<= 120 words; choose the most balanced option and justify briefly)"
}}

User instructions (optional, may guide focus): {req.instructions or "None"}
"""

    # 5) Generate (low temperature to reduce drift)
    try:
        if ai.settings.AI_PROVIDER == "huggingface":
            raw = ai._hf_router_generate(prompt, temperature=0.2, max_tokens=1400)  # if your router supports kwargs
        else:
            # app.services.ai.generate_text should accept at least prompt; add kwargs if available
            raw = ai.generate_text(prompt)
    except Exception as e:
        raise HTTPException(500, f"AI generation failed: {e}")

    # 6) Parse/repair JSON and render Markdown
    try:
        payload = _force_json(raw)
    except Exception as e:
        # Last-resort: ask model to repair into JSON only
        repair_prompt = f"""
You previously returned non-JSON. Convert the following into VALID JSON STRICTLY matching the schema. 
Return ONLY JSON, nothing else.

TEXT:
{raw}
"""
        try:
            if ai.settings.AI_PROVIDER == "huggingface":
                repaired = ai._hf_router_generate(repair_prompt, temperature=0.0, max_tokens=1200)
            else:
                repaired = ai.generate_text(repair_prompt)
            payload = _force_json(repaired)
        except Exception as e2:
            raise HTTPException(500, f"AI returned invalid JSON and repair failed: {e2}")

    # 7) Build Markdown for client
    solutions_markdown = _json_to_markdown(payload)

    # 8) Gather filenames shown to user
    filenames = []
    for f in files:
        name = f.get("filename")
        if name:
            filenames.append(name)

    return GenerateResponse(
        case_id=str(case_id),
        solutions=solutions_markdown,
        context_docs=filenames
    )


