from fastapi import FastAPI
from pydantic import BaseModel
import os
import requests

app = FastAPI()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

class Query(BaseModel):
    query: str

def is_detailed_query(text: str) -> bool:
    keywords = [
        "detail", "detailed", "explain", "full", "complete",
        "deep", "in depth", "step by step"
    ]
    return any(k in text.lower() for k in keywords)

@app.post("/chat")
def chat(q: Query):
    user_query = q.query.strip()

    if not user_query:
        return {"answer": "Please ask a valid auto-related question."}

    # Decide response style
    if is_detailed_query(user_query):
        system_prompt = (
            "You are an automobile expert. "
            "Give a detailed, structured, easy-to-understand explanation. "
            "Use bullet points if helpful."
        )
    else:
        system_prompt = (
            "You are an automobile expert. "
            "Give a clear, concise, and practical answer in 5–7 lines."
        )

    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {
                        "text": f"{system_prompt}\n\nQuestion: {user_query}"
                    }
                ]
            }
        ]
    }

    try:
        response = requests.post(
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-3-flash-preview:generateContent",
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": GEMINI_API_KEY
            },
            json=payload,
            timeout=20
        )

        data = response.json()

        answer = (
            data["candidates"][0]["content"]["parts"][0]["text"]
            if "candidates" in data else
            "Unable to generate response."
        )

        return {"answer": answer}

    except Exception as e:
        return {"answer": "Failed to get response from Gemini."}

