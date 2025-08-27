import os
from typing import List
import numpy as np
import torch
from transformers import AutoTokenizer, AutoModel
from openai import OpenAI
from app.config import settings

# ---------------- Legal-BERT Embeddings ----------------
_tokenizer = None
_model = None

def _load_embedder():
    global _tokenizer, _model
    if _tokenizer and _model:
        return
    _tokenizer = AutoTokenizer.from_pretrained(settings.EMBEDDING_MODEL)
    _model = AutoModel.from_pretrained(settings.EMBEDDING_MODEL)
    _model.eval()

@torch.no_grad()
def embed_texts(texts: List[str]) -> List[np.ndarray]:
    _load_embedder()
    inputs = _tokenizer(
        texts,
        padding=True,
        truncation=True,
        return_tensors="pt",
        max_length=512
    )
    outputs = _model(**inputs)
    embeddings = outputs.last_hidden_state.mean(dim=1)
    return embeddings.cpu().numpy()

def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

# ---------------- Hugging Face / OpenAI Router ----------------
client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=os.environ.get("HF_TOKEN")   or settings.HUGGINGFACE_API_TOKEN
)

def _hf_router_generate(prompt: str) -> str:
    completion = client.chat.completions.create(
        model="HuggingFaceH4/zephyr-7b-beta:featherless-ai",
        messages=[{"role": "user", "content": prompt}],
    )
    return completion.choices[0].message.content.strip()

# ---------------- Main Solution Generation ----------------
def generate_solution(case_id: str, case_texts: List[str], instructions: str = "", top_k: int = 3) -> dict:
    """
    Generates AI-powered settlement solutions based on uploaded case documents.
    Returns:
        {
            "solutions": str,
            "used_contexts": List[str]  # which documents were used
        }
    """
    if not case_texts:
        context = "No case documents were provided."
        used_docs = []
    else:
        # Embed all docs
        embeddings = embed_texts(case_texts)

        # Embed query
        query_emb = embed_texts([instructions or "legal dispute resolution"])[0]

        # Compute similarity scores
        sims = [cosine_similarity(query_emb, e) for e in embeddings]

        # Pick top-k
        top_indices = np.argsort(sims)[-top_k:][::-1]
        selected_docs = [case_texts[i] for i in top_indices]
        context = "\n\n---\n\n".join(selected_docs)
        used_docs = selected_docs

    # Build AI prompt
    prompt = f"""
You are an expert legal mediator AI. 
Case ID: {case_id}

Relevant Case Context (from uploaded docs):
{context}

Guidelines:
- Propose at least 3 detailed settlement solutions.
- Each solution must have a **title**.
- Write 2–3 paragraphs explaining the idea.
- Include **Pros and Cons** for both parties.
- Suggest a **recommended next step**.
- Use plain, human-readable English.
- Format the response with Markdown.

{instructions}
    """

    if settings.AI_PROVIDER == "huggingface":
        solutions_text = _hf_router_generate(prompt)
    else:
        solutions_text = (
            "### Option 1: Mutual Settlement\n- Structured repayment plan.\n\n"
            "### Option 2: Mediation\n- Third-party mediator.\n\n"
            "### Option 3: Binding Arbitration\n- Arbitrator decision is final."
        )

    return {"solutions": solutions_text, "used_contexts": used_docs}
def generate_text(prompt: str) -> str:
    """Generic function to generate text from prompt."""
    if settings.AI_PROVIDER == "huggingface":
        return _hf_router_generate(prompt)
    else:
        # fallback mock
        return (
            "### Option 1: Mutual Settlement\n"
            "- Parties agree on a structured repayment plan.\n\n"
            "### Option 2: Mediation with Neutral Facilitator\n"
            "- A third-party mediator helps parties find middle ground.\n\n"
            "### Option 3: Binding Arbitration\n"
            "- Both parties present arguments to an arbitrator whose decision is final."
        )
