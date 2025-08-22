import os, json
from dataclasses import dataclass
from typing import List, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer
from openai import OpenAI
from dotenv import load_dotenv
from rapidfuzz import fuzz, process

from prompts import build_messages

load_dotenv()

@dataclass
class RetrievalResult:
    item: dict
    score: float

class FAQEngine:
    def __init__(self, faq_path: str = "data/faq.json"):
        self.faq_path = faq_path
        self.faq = self._load_faq()
        self.embed_model_name = os.getenv("EMBEDDING_MODEL","all-MiniLM-L6-v2")
        self.top_k = int(os.getenv("TOP_K","3"))
        self.sim_threshold = float(os.getenv("SIM_THRESHOLD","0.55"))

        # Embedding model (local, lightweight)
        self.model = SentenceTransformer(self.embed_model_name)
        self.faq_q_texts = [x["question"] for x in self.faq]
        self.faq_embeddings = self.model.encode(self.faq_q_texts, normalize_embeddings=True)

        # LLM client (optional)
        self.openai_key = os.getenv("OPENAI_API_KEY")
        self.openai_model = os.getenv("OPENAI_MODEL","gpt-4o-mini")
        self.client = OpenAI() if self.openai_key else None

    def _load_faq(self):
        with open(self.faq_path,"r",encoding="utf-8") as f:
            return json.load(f)

    def _cosine_topk(self, query: str, k: int) -> List[RetrievalResult]:
        q_emb = self.model.encode([query], normalize_embeddings=True)[0]
        sims = np.dot(self.faq_embeddings, q_emb)  # since normalized, this is cosine
        top_idx = np.argsort(-sims)[:k]
        results = [RetrievalResult(self.faq[i], float(sims[i])) for i in top_idx]
        return results

    def _fallback_keyword(self, query: str, k: int) -> List[RetrievalResult]:
        # Simple fuzzy match fallback using RapidFuzz (token_set_ratio)
        scored = []
        for item in self.faq:
            s = fuzz.token_set_ratio(query, item["question"]) / 100.0
            scored.append(RetrievalResult(item=item, score=s*0.6))  # dampened to keep cosine primary
        scored.sort(key=lambda r: r.score, reverse=True)
        return scored[:k]

    def retrieve(self, query: str) -> List[RetrievalResult]:
        primary = self._cosine_topk(query, self.top_k)
        # If the top cosine similarity is weak, try a fuzzy fallback to rescue wording differences
        if primary and primary[0].score < self.sim_threshold:
            fallback = self._fallback_keyword(query, self.top_k)
            # mix and uniq
            mix = {id(r.item): r for r in (primary + fallback)}
            out = list(mix.values())
            out.sort(key=lambda r: r.score, reverse=True)
            return out[:self.top_k]
        return primary

    def answer(self, question: str) -> dict:
        hits = self.retrieve(question)
        top_score = hits[0].score if hits else 0.0

        # If we truly have no reasonable match, answer "I don’t know."
        if top_score < self.sim_threshold * 0.9:  # slightly stricter
            return {"answer":"I don’t know.","matches":[],
                    "reason":"Low similarity score; no confident match."}

        context_items = [h.item for h in hits]
        # If no LLM key, return the top answer directly (deterministic baseline)
        if not self.client:
            return {"answer": context_items[0]["answer"], "matches":[{"question":m.item["question"],"score":round(m.score,3)} for m in hits],
                    "reason":"No OPENAI_API_KEY found; returned top retrieved FAQ answer."}

        messages = build_messages(question, context_items)
        resp = self.client.chat.completions.create(
            model=self.openai_model,
            messages=messages,
            temperature=0.0,
        )
        final = resp.choices[0].message.content.strip()

        # If the model ignored instructions, enforce the rule
        if "I don’t know" in final or "I don't know" in final:
            answer = "I don’t know."
        else:
            answer = final

        return {
            "answer": answer,
            "matches":[{"question":m.item["question"],"score":round(m.score,3)} for m in hits],
            "reason": f"Top similarity {top_score:.3f}. Used few-shot + constrained context."
        }

# Simple CLI usage
if __name__ == "__main__":
    eng = FAQEngine()
    while True:
        try:
            q = input("Q: ").strip()
            if not q: 
                continue
            out = eng.answer(q)
            print("A:", out["answer"])
            print("Matches:", out["matches"])
            print("—", out["reason"])
        except (EOFError, KeyboardInterrupt):
            break
