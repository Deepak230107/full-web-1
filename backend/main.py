from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from rag import generate_answer


# ==========================================
# CREATE FASTAPI APP
# ==========================================

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# REQUEST MODEL
# ==========================================

class ChatRequest(BaseModel):

    question: str


# ==========================================
# HOME API
# ==========================================

@app.get("/")
def home():

    return {
        "message": "AI Chatbot API is running!"
    }


# ==========================================
# CHAT API
# ==========================================

@app.post("/chat")
def chat(request: ChatRequest):

    answer = generate_answer(
        request.question
    )

    return {
        "question": request.question,
        "answer": answer
    }