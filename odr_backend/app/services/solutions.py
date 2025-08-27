from typing import List, Dict
from app.services.ai import embed_texts, cosine_similarity, generate_text
from app.services.storage import db
from bson import ObjectId

def _chunk_text(txt: str, chunk_size: int = 1200, overlap: int = 150) -> List[str]:
    words = txt.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i:i+chunk_size])
        chunks.append(chunk)
        i += chunk_size - overlap
    return chunks

def build_solution_options(case_id: str, instructions: str | None = None, top_k: int = 3) -> List[Dict]:
    # Fetch case documents
    col = db()
    case = col["cases"].find_one({"_id": case_id}) or col["cases"].find_one({"_id": ObjectId(case_id)})
    if not case:
        raise ValueError("Case not found")

    files = list(col["fs.files"].find({"metadata.case_id": str(case_id)}))
    texts = []
    for f in files:
        text = f.get("metadata", {}).get("extracted_text") or ""
        if text:
            texts.append(text)

    if not texts:
        texts = ["No substantive text was extracted; proceed with general ODR best practices."]

    # Chunk the texts
    chunks = []
    for t in texts:
        chunks.extend(_chunk_text(t))
    if not chunks:
        chunks = ["No substantive text was extracted; proceed with general ODR best practices."]

    # Embed chunks
    chunk_embs = embed_texts(chunks)

    # Embed instructions/query
    query_text = instructions or "legal dispute resolution"
    query_emb = embed_texts([query_text])[0]

    # Compute similarity
    sims = [cosine_similarity(query_emb, e) for e in chunk_embs]

    # Select top-k relevant chunks
    top_indices = sorted(range(len(sims)), key=lambda i: sims[i], reverse=True)[:top_k]
    selected_chunks = [chunks[i] for i in top_indices]
    context = "\n\n---\n\n".join(selected_chunks)

    # Build prompt
    prompt = f"""
You are an experienced ODR assistant. Based on the dispute materials below, draft THREE distinct settlement proposals.
Each proposal must include: (1) summary of the dispute, (2) terms, (3) obligations & timeline, (4) risks, (5) legal considerations.
Be balanced, neutral, and concrete. Avoid legalese unless necessary. Keep each option 250–350 words.

Additional instructions (if any): {instructions or 'None'}.

DISPUTE MATERIALS (TOP {top_k} RELEVANT CHUNKS):
{context}
"""

    gen = generate_text(prompt)

    # Split or fallback to 3 options
    parts = [p.strip() for p in gen.split("Option") if p.strip()]
    if len(parts) < 3:
        parts = [
            "1) Payment Plan & Mutual Release\n" + gen,
            "2) Mediation then Arbitration (Med-Arb)\n" + gen,
            "3) Product/Service Remediation + Cost Sharing\n" + gen,
        ]

    # Return structured options
    options = []
    for i, p in enumerate(parts[:3], start=1):
        options.append({"title": f"Option {i}", "body": p, "context": selected_chunks})

    return options
