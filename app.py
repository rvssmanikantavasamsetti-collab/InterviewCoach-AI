"""
============================================================
AI Interview Trainer Agent — Flask Application Entry Point
============================================================
Run with:  python app.py
Prod:      gunicorn -w 2 -b 0.0.0.0:5000 app:app
============================================================
"""

import os
import json
import uuid
from datetime import datetime

from flask import (
    Flask, render_template, request,
    jsonify, session, redirect, url_for,
)
from dotenv import load_dotenv

# Load environment variables from .env before anything else
load_dotenv()

import agent as interview_agent

# ── Flask App ─────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key-change-in-prod")
app.config["SESSION_TYPE"]      = "filesystem"
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # 2 MB max payload


# ── Helper — session initialisation ──────────────────────────────────────────
def _init_session() -> None:
    if "session_id" not in session:
        session["session_id"]    = str(uuid.uuid4())
    if "chat_history" not in session:
        session["chat_history"]  = []
    if "questions_asked" not in session:
        session["questions_asked"] = 0
    if "session_start" not in session:
        session["session_start"] = datetime.now().isoformat()
    if "current_profile" not in session:
        session["current_profile"] = {
            "job_role": "Software Engineer",
            "domain":   "Software Development",
            "level":    "intermediate",
            "style":    "technical",
            "skills":   "",
        }


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Serve the main single-page application."""
    _init_session()
    domains = interview_agent.get_supported_roles()
    levels  = interview_agent.get_difficulty_levels()
    styles  = interview_agent.get_interview_styles()
    return render_template(
        "index.html",
        domains=domains,
        levels=levels,
        styles=styles,
        session_id=session.get("session_id"),
        agent_name=interview_agent.AGENT_INSTRUCTIONS["agent_name"],
    )


@app.route("/api/profile", methods=["POST"])
def update_profile():
    """Update the candidate's session profile."""
    _init_session()
    data = request.get_json(force=True) or {}

    profile = session.get("current_profile", {})
    profile.update({
        "job_role": data.get("job_role", profile.get("job_role", "Software Engineer")),
        "domain":   data.get("domain",   profile.get("domain",   "Software Development")),
        "level":    data.get("level",    profile.get("level",    "intermediate")),
        "style":    data.get("style",    profile.get("style",    "technical")),
        "skills":   data.get("skills",   profile.get("skills",   "")),
    })
    session["current_profile"] = profile
    session.modified = True

    return jsonify({"status": "ok", "profile": profile})


@app.route("/api/chat", methods=["POST"])
def chat():
    """Handle a conversational turn with the AI agent."""
    _init_session()
    data    = request.get_json(force=True) or {}
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"error": "Empty message"}), 400

    profile = session.get("current_profile", {})
    history = session.get("chat_history", [])

    # Append user message
    history.append({"role": "user", "content": message, "timestamp": datetime.now().isoformat()})

    try:
        response = interview_agent.chat_with_agent(
            user_message=message,
            job_role=profile.get("job_role", "Software Engineer"),
            domain=profile.get("domain",   "Software Development"),
            level=profile.get("level",     "intermediate"),
            style=profile.get("style",     "technical"),
            history=history,
        )
    except Exception as exc:
        response = f"⚠️ Agent error: {str(exc)}. Please verify your IBM_API_KEY and IBM_PROJECT_ID in .env."

    # Append assistant reply
    history.append({"role": "assistant", "content": response, "timestamp": datetime.now().isoformat()})

    # Limit stored history
    max_hist = int(os.getenv("MAX_SESSION_HISTORY", 50))
    if len(history) > max_hist:
        history = history[-max_hist:]

    session["chat_history"]   = history
    session["questions_asked"] = session.get("questions_asked", 0) + 1
    session.modified = True

    return jsonify({
        "response":  response,
        "timestamp": datetime.now().isoformat(),
        "questions_asked": session["questions_asked"],
    })


@app.route("/api/generate-questions", methods=["POST"])
def generate_questions():
    """Generate a batch of interview questions."""
    _init_session()
    data    = request.get_json(force=True) or {}
    profile = session.get("current_profile", {})

    job_role = data.get("job_role", profile.get("job_role", "Software Engineer"))
    domain   = data.get("domain",   profile.get("domain",   "Software Development"))
    level    = data.get("level",    profile.get("level",    "intermediate"))
    style    = data.get("style",    profile.get("style",    "technical"))
    skills   = data.get("skills",   profile.get("skills",   ""))
    count    = min(int(data.get("count", 5)), 10)  # cap at 10

    try:
        questions = interview_agent.generate_interview_questions(
            job_role=job_role, domain=domain, level=level,
            style=style, skills=skills, count=count,
        )
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500

    return jsonify({
        "questions": questions,
        "metadata": {"job_role": job_role, "domain": domain, "level": level, "style": style},
    })


@app.route("/api/model-answer", methods=["POST"])
def model_answer():
    """Return a model answer for a given question."""
    _init_session()
    data     = request.get_json(force=True) or {}
    question = data.get("question", "").strip()

    if not question:
        return jsonify({"error": "No question provided"}), 400

    profile = session.get("current_profile", {})
    try:
        answer = interview_agent.get_model_answer(
            question=question,
            job_role=profile.get("job_role", "Software Engineer"),
            domain=profile.get("domain",   "Software Development"),
            level=profile.get("level",     "intermediate"),
            style=profile.get("style",     "technical"),
        )
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500

    return jsonify({"answer": answer, "question": question})


@app.route("/api/assess-response", methods=["POST"])
def assess_response():
    """Evaluate a candidate's answer to an interview question."""
    _init_session()
    data               = request.get_json(force=True) or {}
    question           = data.get("question", "").strip()
    candidate_response = data.get("response", "").strip()

    if not question or not candidate_response:
        return jsonify({"error": "Both question and response are required"}), 400

    profile = session.get("current_profile", {})
    try:
        feedback = interview_agent.assess_candidate_response(
            question=question,
            candidate_response=candidate_response,
            job_role=profile.get("job_role", "Software Engineer"),
            domain=profile.get("domain",   "Software Development"),
            level=profile.get("level",     "intermediate"),
            style=profile.get("style",     "technical"),
        )
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500

    return jsonify({"feedback": feedback, "question": question})


@app.route("/api/prep-plan", methods=["POST"])
def prep_plan():
    """Generate a personalised preparation plan."""
    _init_session()
    data     = request.get_json(force=True) or {}
    profile  = session.get("current_profile", {})
    timeline = data.get("timeline", "2 weeks")

    try:
        plan = interview_agent.get_preparation_plan(
            job_role=profile.get("job_role", "Software Engineer"),
            domain=profile.get("domain",   "Software Development"),
            level=profile.get("level",     "intermediate"),
            timeline=timeline,
        )
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500

    return jsonify({"plan": plan})


@app.route("/api/history", methods=["GET"])
def get_history():
    """Return the current session chat history."""
    _init_session()
    return jsonify({
        "history":         session.get("chat_history", []),
        "questions_asked": session.get("questions_asked", 0),
        "session_start":   session.get("session_start"),
        "profile":         session.get("current_profile", {}),
    })


@app.route("/api/reset", methods=["POST"])
def reset_session():
    """Clear chat history and reset session counters."""
    session.clear()
    _init_session()
    return jsonify({"status": "reset", "session_id": session["session_id"]})


@app.route("/api/config", methods=["GET"])
def get_config():
    """Return public agent configuration for the frontend."""
    ai = interview_agent.AGENT_INSTRUCTIONS
    return jsonify({
        "agent_name":    ai["agent_name"],
        "domains":       ai["supported_domains"],
        "levels":        list(ai["difficulty_levels"].keys()),
        "styles":        ai["interview_styles"],
        "model_id":      interview_agent.WATSONX_MODEL_ID,
    })


# ── Application Bootstrap ─────────────────────────────────────────────────────

if __name__ == "__main__":
    port  = int(os.getenv("FLASK_PORT",  5000))
    host  = os.getenv("FLASK_HOST",  "0.0.0.0")
    debug = os.getenv("FLASK_DEBUG", "False").lower() == "true"

    print("=" * 60)
    print(f"  🤖  {interview_agent.AGENT_INSTRUCTIONS['agent_name']}")
    print(f"  🔗  IBM Watsonx.ai  ·  {interview_agent.WATSONX_MODEL_ID}")
    print(f"  🌐  http://{host}:{port}")
    print("=" * 60)

    app.run(host=host, port=port, debug=debug)
