import os
from fastapi import FastAPI
from pydantic import BaseModel
from engine import FAQEngine

app = FastAPI(title="Smart FAQ Bot")

engine = FAQEngine()

class AskRequest(BaseModel):
    question: str

@app.post("/ask")
def ask(req: AskRequest):
    return engine.answer(req.question)

@app.get("/health")
def health():
    return {"status":"ok"}
