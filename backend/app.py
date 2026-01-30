from fastapi import FastAPI
from pydantic import BaseModel
import os
import requests

app = FastAPI()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

GEMINI_URL = (
    "https://generativelanguage.googleapis.com/"
    "v1beta/models/gemini-3-flash-preview:generateContent"
)

class Query(BaseModel):
    query: str

@app.post("/chat")
def chat(q: Query):
    if not q.query.strip():
        return {"answer": "Please ask a valid question."}

    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": (
                            "You are an automobile expert. "
                            "Answer with the latest and accurate information.\n\n"
                            f"Question: {q.query}"
                        )
                    }
                ]
            }
        ]
    }

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": GEMINI_API_KEY
    }

    try:
        response = requests.post(
            GEMINI_URL,
            headers=headers,
            json=payload,
            timeout=20
        )

        if response.status_code != 200:
            print("Gemini API error:", response.text)
            return {"answer": "Failed to get response from Gemini."}

        data = response.json()

        answer = (
            data["candidates"][0]
            ["content"]["parts"][0]["text"]
        )

        return {"answer": answer}

    except Exception as e:
        print("Exception:", e)
        return {"answer": "Failed to get response from Gemini."}

