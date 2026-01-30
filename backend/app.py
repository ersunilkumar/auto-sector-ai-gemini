from fastapi import FastAPI
from pydantic import BaseModel
import os
import requests

app = FastAPI()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

class Query(BaseModel):
    query: str

def wants_detailed_answer(text: str) -> bool:
    keywords = [
        "detail", "detailed", "explain", "full", "complete",
        "deep", "in depth", "step by step"
    ]
    return any(k in text.lower() for k in keywords)

@app.post("/chat")
def chat(q: Query):
    user_query = q.query.strip()

    if not user_query:
        return {"answer": "Please ask a valid question related to the auto sector."}

    # Decide response style
    if wants_detailed_answer(user_query):
        system_instruction = (
            "You are an automobile expert. "
            "Give a detailed, structured explanation with headings or bullet points. "
            "Be informative and clear."
        )
    else:
        system_instruction = (
            "You are an automobile expert. "
            "Give a concise, practical answer in 5–7 lines. "
            "Avoid unnecessary details."
        )

    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {
                        "text": f"{system_instruction}\n\nQuestion: {user_query}"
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
            timeout=25
        )

        data = response.json()

        if "candidates" in data:
            answer = data["candidates"][0]["content"]["parts"][0]["text"]
        else:
            answer = "I couldn’t generate an answer right now."

        return {"answer": answer}

    except Exception as e:
        return {"answer": "Failed to get response from Gemini."}

