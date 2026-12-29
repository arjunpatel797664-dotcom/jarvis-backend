import os
import json
from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai

app = FastAPI()

# GitHub Pages HUD se connect karne ke liye CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Key environment variable se lo (hardcode mat karna)
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

MEMORY_FILE = "jarvis_memory.json"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"notes": [], "history": []}

def save_memory(mem):
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(mem, f, ensure_ascii=False, indent=2)

class Command(BaseModel):
    text: str

SYSTEM_PROMPT = """
Tum Arjun ka personal AI assistant J.A.R.V.I.S. ho.
Short, sharp, aur Hinglish mein reply karo.
Arjun ek wholesale mobile phone shop chalata hai aur Land of Jail mein alliance leader hai.
"""

@app.get("/")
def home():
    return {"status": "JARVIS online", "time": datetime.now().isoformat()}

@app.post("/ask")
def ask_jarvis(cmd: Command):
    mem = load_memory()
    q = cmd.text.strip()

    # Quick local tool: Note save karna
    if q.lower().startswith("note:") or q.lower().startswith("yaad rakhna "):
        note_text = q.split(":", 1)[-1].replace("yaad rakhna ", "").strip()
        mem["notes"].append({"text": note_text, "time": datetime.now().strftime("%Y-%m-%d %H:%M")})
        save_memory(mem)
        return {"reply": f"Note save kar liya, Arjun: {note_text}"}

    # Recent context
    recent_notes = mem["notes"][-5:]
    prompt = f"{SYSTEM_PROMPT}\nSaved Notes: {recent_notes}\nUser: {q}"

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    reply_text = response.text

    mem["history"].append({"user": q, "jarvis": reply_text})
    mem["history"] = mem["history"][-20:]
    save_memory(mem)

    return {"reply": reply_text}
