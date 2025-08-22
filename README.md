# Smart FAQ Bot (Starter Kit)

A minimal, production-friendly FAQ bot that answers strictly from a fixed document using few-shot prompting and semantic retrieval.

## 1) Requirements
- Python 3.10+
- (Optional) OpenAI API key for LLM answers (fallback returns retrieved FAQ answer if missing)
- Internet access for first-time embedding model download

## 2) Setup
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Copy env file
cp .env.example .env  # Windows: copy .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

## 3) Run (Streamlit UI)
```bash
streamlit run ui_streamlit.py
```

## 4) Run (FastAPI)
```bash
uvicorn app:app --reload --port 8000
# Then POST: {"question":"What is the refund policy?"} to http://localhost:8000/ask
```

## 5) Add your own FAQ
Edit `data/faq.json` to your Q/A pairs. Keep fields as:
```json
[
  {"question":"...", "answer":"..."},
  ...
]
```

## 6) How it works
- Embeds all FAQ questions using `all-MiniLM-L6-v2` (local, lightweight).
- Retrieves top-k similar Q/As for a user question.
- Uses few-shot prompting to force the model to answer only from the retrieved context.
- If similarity is low or content is missing → returns **"I don’t know."**

## 7) Tuning knobs
- `SIM_THRESHOLD` (default 0.55). Raise if you want stricter "I don’t know".
- `TOP_K` (default 3). Increase if answers span multiple entries.
- Replace the embedding model or use OpenAI embeddings if preferred.

## 8) Notes
- Without `OPENAI_API_KEY`, the engine returns the top retrieved FAQ answer (deterministic baseline).
- First run will download a small embedding model (~80MB).
