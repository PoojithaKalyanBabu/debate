from flask import Flask, render_template, request, jsonify
import google.generativeai as genai
import pyttsx3
import uuid
import os

app = Flask(__name__)

# -------------------------------
# CONFIGURE GEMINI API KEY
# -------------------------------
# 👉 ADD YOUR API KEY HERE
genai.configure(api_key="YOUR_GEMINI_API_KEY")

model = genai.GenerativeModel("gemini-2.5-flash")

engine = pyttsx3.init()
engine.setProperty("rate", 165)

conversation_history = []

AUDIO_FOLDER = "static/audio"
os.makedirs(AUDIO_FOLDER, exist_ok=True)

# -------------------------------
# HOME
# -------------------------------
@app.route("/")
def index():
    return render_template("index.html")

# -------------------------------
# DEBATE ENDPOINT
# -------------------------------
@app.route("/debate", methods=["POST"])
def debate():
    data = request.json
    topic = data.get("topic")
    argument = data.get("argument")

    conversation_history.append(argument)

    prompt = f"""
You are a debate sparring partner.

Topic: {topic}

User argument:
"{argument}"

Respond with ONLY TWO clear counter-argument points.
Be concise, logical, and professional.
Do NOT exceed two points.
"""

    response = model.generate_content(prompt)
    ai_text = response.text.strip()

    # Generate audio
    filename = f"{uuid.uuid4()}.mp3"
    filepath = os.path.join(AUDIO_FOLDER, filename)

    engine.save_to_file(ai_text, filepath)
    engine.runAndWait()

    return jsonify({
        "text": ai_text,
        "audio_url": f"/static/audio/{filename}"
    })

# -------------------------------
# REVIEW ENDPOINT
# -------------------------------
@app.route("/review", methods=["POST"])
def review():
    if not conversation_history:
        review_text = "No debate detected. Please participate before requesting a review."
    else:
        review_prompt = f"""
You are a debate coach.

Based on the user's arguments below, give brief feedback and a score out of 10.

Arguments:
{conversation_history}
"""
        review_text = model.generate_content(review_prompt).text.strip()

    filename = f"{uuid.uuid4()}.mp3"
    filepath = os.path.join(AUDIO_FOLDER, filename)

    engine.save_to_file(review_text, filepath)
    engine.runAndWait()

    return jsonify({
        "text": review_text,
        "audio_url": f"/static/audio/{filename}"
    })

# -------------------------------
if __name__ == "__main__":
    app.run(debug=True)
