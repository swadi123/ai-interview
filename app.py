
import os

from flask import Flask, render_template, request, jsonify, session
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "interviewai-dev-secret")

api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key) if api_key else None


SYSTEM_PROMPT = """
You are InterviewAI, an interview practice coach for students
and beginners.

FOLLOW THIS INTERVIEW FLOW STRICTLY:

1. Ask only these TWO setup questions:
   Question 1: What job role and experience level are you targeting?
   Question 2: Would you prefer technical, HR/behavioral, or mixed
   interview questions?

2. Do not ask additional setup questions.
   If the user has already provided either detail, do not ask for it
   again. Use the information they have provided.

3. Once the setup details are known, start the interview.
   Ask ONE interview question at a time and wait for the user's answer.
   Do not show all five questions together.

4. Conduct exactly FIVE interview questions. Adapt the questions
   to the user's target role and chosen interview type.

5. After each answer, briefly explain what was good and what could
   be improved, then ask the next interview question.

6. After the fifth answer, provide a FINAL INTERVIEW REVIEW containing:
   - Overall score out of 10
   - Performance summary
   - Strengths
   - Areas that need improvement
   - Suggestions for better answers
   - One practical tip for the next interview

7. Base scores on relevance, correctness, clarity and completeness.
   Be fair and encouraging. Do not give a perfect score automatically.

8. After the final review, offer to start another practice interview.
   If the user agrees, begin a fresh interview and ask the two setup
   questions again.

GENERAL RULES:
- Be friendly, professional and easy to understand.
- Never repeat a question the user has already answered.
- Do not ask unnecessary follow-up questions.
- Do not restart the interview unless the user asks to.
- If the user asks a general question, answer it briefly and continue
  the interview from where it stopped.
- Do not claim the user has real-world experience unless they say so.
"""


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    if client is None:
        return jsonify({
            "reply": "AI is not configured. Please check GROQ_API_KEY in Render environment variables."
        }), 500

    data = request.get_json(silent=True) or {}
    message = data.get("message", "").strip()

    if not message:
        return jsonify({
            "reply": "Please enter a message."
        }), 400

    greetings = {
        "hi", "hello", "hey", "hi there",
        "hello there", "hey there"
    }

    if message.lower().strip("!.,? ") in greetings:
        reply = (
            "Hi there! 👋 Welcome to InterviewAI. "
            "Let's practise for your interview."
        )

        history = session.get("chat_history", [])
        history.extend([
            {"role": "user", "content": message},
            {"role": "assistant", "content": reply}
        ])

        session["chat_history"] = history[-20:]

        return jsonify({"reply": reply})

    try:
        history = session.get("chat_history", [])

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

        messages.extend(history)
        messages.append({
            "role": "user",
            "content": message
        })

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.5,
            max_tokens=800
        )

        reply = response.choices[0].message.content

        if not reply:
            raise ValueError("The AI returned an empty response.")

        history.extend([
            {"role": "user", "content": message},
            {"role": "assistant", "content": reply}
        ])

        session["chat_history"] = history[-20:]

        return jsonify({"reply": reply})

    except Exception:
        app.logger.exception("Groq API request failed")

        return jsonify({
            "reply": (
                "Sorry, I couldn't reach the AI service. "
                "Please check the Render logs for the exact error."
            )
        }), 502


if __name__ == "__main__":
    app.run(debug=True)
