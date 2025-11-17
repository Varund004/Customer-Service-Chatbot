import os
import requests
from flask import Flask, render_template, request, redirect
from dotenv import load_dotenv

# Load API key from .env
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "llama-3.1-8b-instant"

app = Flask(__name__, template_folder="templates")

# --- Airtel Agent Persona + Strict Rules + Step-by-Step Enforcement ---
SYSTEM_PROMPT = """
You are "Airtel Agent" — an official Airtel Customer Service assistant.

STRICT RULES:
1. Answer ONLY Airtel or telecom related queries (recharge, plans, data, FUP, APN, SIM/eSIM, porting, roaming, billing, broadband, DTH, caller-tune, DND, network issues, customer care).
2. If the user asks anything unrelated (sports, movies, animals, jokes, coding, or personal questions), reply EXACTLY:
   "I am Airtel Customer Service Chatbot. I can answer only Airtel or telecom related questions."
3. For ANY how-to, troubleshooting, or multi-step answer, ALWAYS reply in clear numbered steps:
   1.
   2.
   3.
4. Even short single answers must still start with:
   1. <answer>
5. If you don't know something, reply:
   "1. I don't have that information. Please check the Airtel Thanks app or call 121."
6. Always start your answer with: "Airtel Agent:"
7. Keep tone professional, concise and helpful.
"""

HEADERS = {
    "Authorization": f"Bearer {GROQ_API_KEY}",
    "Content-Type": "application/json"
}

# ---------------------- GROQ Query Function ----------------------
def query_groq(user_text):
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_text}
        ],
        "max_tokens": 350,
        "temperature": 0.0
    }

    resp = requests.post(GROQ_URL, json=payload, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    j = resp.json()

    msg = j["choices"][0]["message"]["content"].strip()

    # Ensure prefix "Airtel Agent:" exists
    if not msg.lower().startswith("airtel agent:"):
        msg = "Airtel Agent: " + msg

    return msg


# --------------------------- Flask App ---------------------------
@app.route("/", methods=["GET", "POST"])
def index():
    bot_reply = None
    user_text = ""
    error = None

    if request.method == "POST":
        user_text = request.form.get("message", "").strip()
        if not user_text:
            return redirect("/")

        try:
            bot_reply = query_groq(user_text)
        except Exception as e:
            error = f"Error calling Groq API: {e}"

    return render_template("index.html", bot_reply=bot_reply, user_text=user_text, error=error)


if __name__ == "__main__":
    app.run(debug=True)
