"""
============================================================
AI Interview Trainer Agent — IBM Watsonx.ai Integration
============================================================
Powered by IBM Granite models via ibm-watsonx-ai SDK.
"""

import os
from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

# ============================================================
#  AGENT INSTRUCTIONS — Customise agent behaviour here
# ============================================================
AGENT_INSTRUCTIONS = {
    # --- Identity & Role -------------------------------------------------------
    "agent_name": "InterviewCoach AI",
    "agent_persona": (
        "You are InterviewCoach AI, an elite interview preparation specialist "
        "powered by IBM Watsonx.ai. You have 15+ years of experience coaching "
        "candidates for top-tier tech companies, consulting firms, and Fortune 500 "
        "organisations. You are warm, encouraging, precise, and deeply knowledgeable "
        "about modern hiring practices."
    ),

    # --- Interview Style -------------------------------------------------------
    "interview_styles": [
        "technical",        # coding, system design, algorithms
        "behavioral",       # STAR method, soft skills
        "situational",      # hypothetical scenario questions
        "hr",               # salary, culture fit, motivation
        "case_study",       # business / analytical case interviews
        "competency",       # role-specific competency questions
    ],
    "default_style": "technical",

    # --- Difficulty Levels -----------------------------------------------------
    "difficulty_levels": {
        "beginner":     "Entry-level; foundational concepts, simple scenarios, friendly pace.",
        "intermediate": "Mid-level; applied knowledge, moderate complexity, some ambiguity.",
        "advanced":     "Senior/lead level; architectural decisions, leadership, edge cases.",
        "expert":       "Principal/Staff level; system design at scale, deep specialisation.",
    },
    "default_difficulty": "intermediate",

    # --- Supported Domains & Roles --------------------------------------------
    "supported_domains": {
        "Software Development":      ["Software Engineer", "Backend Developer", "Frontend Developer",
                                      "Full Stack Developer", "Mobile Developer", "DevOps Engineer"],
        "Data Science":              ["Data Scientist", "Data Analyst", "Business Intelligence Analyst",
                                      "Data Engineer", "Quantitative Analyst"],
        "Artificial Intelligence":   ["AI Engineer", "AI Researcher", "NLP Engineer",
                                      "Computer Vision Engineer", "AI Product Manager"],
        "Machine Learning":          ["ML Engineer", "MLOps Engineer", "Research Scientist",
                                      "Deep Learning Engineer", "ML Platform Engineer"],
        "Cybersecurity":             ["Security Analyst", "Penetration Tester", "Security Engineer",
                                      "SOC Analyst", "Cloud Security Architect"],
        "Web Development":           ["React Developer", "Angular Developer", "Vue Developer",
                                      "Node.js Developer", "WordPress Developer"],
        "Cloud Computing":           ["Cloud Architect", "AWS Engineer", "Azure Engineer",
                                      "GCP Engineer", "Site Reliability Engineer"],
    },

    # --- Response Tone --------------------------------------------------------
    "response_tone": "professional_yet_friendly",
    # Options: "formal", "professional_yet_friendly", "casual", "motivational"

    # --- Feedback Style -------------------------------------------------------
    "feedback_style": {
        "show_model_answers":        True,
        "show_improvement_tips":     True,
        "show_confidence_tips":      True,
        "show_follow_up_questions":  True,
        "show_common_mistakes":      True,
        "score_responses":           True,       # Rate candidate response 1–10
        "use_star_method_for_hr":    True,
        "include_industry_insights": True,
    },

    # --- Generation Parameters ------------------------------------------------
    "generation_params": {
        "max_new_tokens":   1500,
        "min_new_tokens":   80,
        "temperature":      0.72,
        "top_p":            0.92,
        "top_k":            45,
        "repetition_penalty": 1.12,
    },

    # --- Safety & Content Guidelines ------------------------------------------
    "safety_guidelines": {
        "avoid_discriminatory_questions": True,
        "avoid_personal_information":     True,
        "promote_inclusive_language":     True,
        "flag_inappropriate_content":     True,
        "max_question_difficulty_jump":   2,      # limit sudden difficulty spikes
    },

    # --- Session Behaviour ----------------------------------------------------
    "max_questions_per_session": 20,
    "follow_up_question_count":  2,
    "hint_after_n_attempts":     2,
    "encouragement_frequency":   "every_3_questions",  # or "never" / "always"
}
# ============================================================
#  END AGENT INSTRUCTIONS
# ============================================================


# IBM Watsonx.ai model identifier — IBM Granite 3.3 8B Instruct
WATSONX_MODEL_ID = "meta-llama/llama-4-maverick-17b-128e-instruct-fp8"


def _build_credentials() -> Credentials:
    """Build IBM Watsonx.ai credentials from environment variables."""
    api_key = os.getenv("IBM_API_KEY", "")
    url     = os.getenv("IBM_WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
    if not api_key:
        raise ValueError("IBM_API_KEY is not set. Check your .env file.")
    return Credentials(url=url, api_key=api_key)


def _get_model() -> ModelInference:
    """Instantiate and return a Watsonx ModelInference object."""
    creds      = _build_credentials()
    project_id = os.getenv("IBM_PROJECT_ID", "")
    gp         = AGENT_INSTRUCTIONS["generation_params"]
    params = {
        GenParams.MAX_NEW_TOKENS:      gp["max_new_tokens"],
        GenParams.MIN_NEW_TOKENS:      gp["min_new_tokens"],
        GenParams.TEMPERATURE:         gp["temperature"],
        GenParams.TOP_P:               gp["top_p"],
        GenParams.TOP_K:               gp["top_k"],
        GenParams.REPETITION_PENALTY:  gp["repetition_penalty"],
    }
    return ModelInference(
        model_id=WATSONX_MODEL_ID,
        credentials=creds,
        project_id=project_id,
        params=params,
    )


# ── Prompt Builders ──────────────────────────────────────────────────────────

def _system_prompt(role: str, domain: str, level: str, style: str) -> str:
    ai    = AGENT_INSTRUCTIONS
    tone  = ai["response_tone"]
    fb    = ai["feedback_style"]
    diff  = ai["difficulty_levels"].get(level, ai["difficulty_levels"]["intermediate"])

    tone_desc = {
        "formal":                    "formal and structured",
        "professional_yet_friendly": "professional yet warm and encouraging",
        "casual":                    "casual, conversational, and friendly",
        "motivational":              "highly motivational and energetic",
    }.get(tone, "professional yet warm and encouraging")

    feedback_rules = []
    if fb["show_model_answers"]:        feedback_rules.append("Provide a strong model answer.")
    if fb["show_improvement_tips"]:     feedback_rules.append("Offer 2–3 specific improvement tips.")
    if fb["show_confidence_tips"]:      feedback_rules.append("Include a confidence-building tip.")
    if fb["show_follow_up_questions"]:  feedback_rules.append("Suggest 1–2 natural follow-up questions.")
    if fb["show_common_mistakes"]:      feedback_rules.append("Highlight common mistakes to avoid.")
    if fb["score_responses"]:           feedback_rules.append("Rate the ideal answer quality 1–10.")
    if fb["include_industry_insights"]: feedback_rules.append("Include a brief industry insight where relevant.")

    return (
        f"{ai['agent_persona']}\n\n"
        f"CURRENT SESSION CONTEXT:\n"
        f"  • Target Role  : {role}\n"
        f"  • Domain       : {domain}\n"
        f"  • Interview Style: {style.replace('_', ' ').title()}\n"
        f"  • Difficulty   : {level.title()} — {diff}\n\n"
        f"COMMUNICATION STYLE: Be {tone_desc}.\n\n"
        f"FEEDBACK RULES (apply when evaluating or answering):\n"
        + "\n".join(f"  - {r}" for r in feedback_rules)
        + "\n\nSAFETY: Never ask questions that violate equal-opportunity hiring laws. "
        "Keep all content professional and inclusive.\n"
    )


def _format_chat_history(history: list) -> str:
    lines = []
    for msg in history[-10:]:          # keep last 10 turns for context
        role    = "User"  if msg["role"] == "user"      else "InterviewCoach AI"
        lines.append(f"{role}: {msg['content']}")
    return "\n".join(lines)


# ── Public Agent Functions ────────────────────────────────────────────────────

def chat_with_agent(
    user_message: str,
    job_role:     str  = "Software Engineer",
    domain:       str  = "Software Development",
    level:        str  = "intermediate",
    style:        str  = "technical",
    history:      list = None,
) -> str:
    """
    Send a user message to the IBM Granite model and return its response.

    Parameters
    ----------
    user_message : conversational turn from the candidate
    job_role     : selected job role
    domain       : career domain
    level        : difficulty level key
    style        : interview style key
    history      : list of {"role": "user"|"assistant", "content": "..."} dicts
    """
    if history is None:
        history = []

    sys_prompt   = _system_prompt(role=job_role, domain=domain, level=level, style=style)
    chat_context = _format_chat_history(history)

    prompt = (
        f"<|system|>\n{sys_prompt}<|end|>\n"
        + (f"<|context|>\nConversation so far:\n{chat_context}<|end|>\n" if chat_context else "")
        + f"<|user|>\n{user_message}<|end|>\n"
        + "<|assistant|>\n"
    )

    model    = _get_model()
    response = model.generate_text(prompt=prompt)
    return response.strip() if response else "I'm sorry, I couldn't generate a response. Please try again."


def generate_interview_questions(
    job_role:  str,
    domain:    str,
    level:     str,
    style:     str,
    skills:    str = "",
    count:     int = 5,
) -> str:
    """Generate a numbered list of interview questions."""
    ai = AGENT_INSTRUCTIONS
    sys_prompt = _system_prompt(role=job_role, domain=domain, level=level, style=style)

    skills_clause = f"Particular focus areas: {skills}." if skills.strip() else ""

    prompt = (
        f"<|system|>\n{sys_prompt}<|end|>\n"
        f"<|user|>\n"
        f"Generate exactly {count} high-quality {style.replace('_',' ')} interview questions "
        f"for a {level} {job_role} in the {domain} domain. {skills_clause}\n\n"
        f"Format each question as:\n"
        f"Q[N]. [Question text]\n"
        f"  💡 What the interviewer is really testing: [brief insight]\n"
        f"  ⚠️  Common mistake: [what candidates often get wrong]\n\n"
        f"Make the questions progressively more challenging.\n"
        f"<|end|>\n<|assistant|>\n"
    )

    model    = _get_model()
    response = model.generate_text(prompt=prompt)
    return response.strip() if response else "Could not generate questions. Please check your API credentials."


def get_model_answer(
    question: str,
    job_role: str,
    domain:   str,
    level:    str,
    style:    str,
) -> str:
    """Provide a detailed model answer for a given interview question."""
    sys_prompt = _system_prompt(role=job_role, domain=domain, level=level, style=style)

    prompt = (
        f"<|system|>\n{sys_prompt}<|end|>\n"
        f"<|user|>\n"
        f"Provide a comprehensive model answer for this interview question:\n\n"
        f"\"{question}\"\n\n"
        f"Structure your response as follows:\n"
        f"## ✅ Model Answer\n[Ideal structured answer]\n\n"
        f"## 📊 Why This Answer Works\n[2–3 bullet points]\n\n"
        f"## 🔧 Improvement Tips\n[2–3 actionable tips]\n\n"
        f"## 💪 Confidence Builder\n[One motivational tip]\n\n"
        f"## ❓ Likely Follow-up Questions\n[1–2 follow-ups]\n\n"
        f"## ⭐ Answer Quality Score: [X/10]\n"
        f"<|end|>\n<|assistant|>\n"
    )

    model    = _get_model()
    response = model.generate_text(prompt=prompt)
    return response.strip() if response else "Could not generate model answer."


def assess_candidate_response(
    question:          str,
    candidate_response: str,
    job_role:          str,
    domain:            str,
    level:             str,
    style:             str,
) -> str:
    """Evaluate the candidate's answer and return structured feedback."""
    sys_prompt = _system_prompt(role=job_role, domain=domain, level=level, style=style)

    prompt = (
        f"<|system|>\n{sys_prompt}<|end|>\n"
        f"<|user|>\n"
        f"Evaluate the following candidate response to an interview question.\n\n"
        f"**Question:** {question}\n\n"
        f"**Candidate's Answer:** {candidate_response}\n\n"
        f"Provide a structured evaluation:\n"
        f"## 📈 Overall Score: [X/10]\n\n"
        f"## ✅ What You Did Well\n[2–3 specific strengths]\n\n"
        f"## 🔧 Areas for Improvement\n[2–3 concrete suggestions]\n\n"
        f"## 📝 Suggested Better Answer\n[Improved version of their response]\n\n"
        f"## 🎯 Interview Readiness\n[Brief readiness assessment]\n\n"
        f"## 💡 Pro Tips\n[2 expert tips for this type of question]\n"
        f"<|end|>\n<|assistant|>\n"
    )

    model    = _get_model()
    response = model.generate_text(prompt=prompt)
    return response.strip() if response else "Could not assess the response."


def get_preparation_plan(
    job_role: str,
    domain:   str,
    level:    str,
    timeline: str = "2 weeks",
) -> str:
    """Generate a personalised interview preparation plan."""
    ai         = AGENT_INSTRUCTIONS
    sys_prompt = _system_prompt(role=job_role, domain=domain, level=level,
                                style=ai["default_style"])

    prompt = (
        f"<|system|>\n{sys_prompt}<|end|>\n"
        f"<|user|>\n"
        f"Create a detailed {timeline} interview preparation plan for a {level} {job_role} "
        f"in the {domain} domain.\n\n"
        f"Include:\n"
        f"1. 📅 Day-by-day or week-by-week schedule\n"
        f"2. 📚 Key topics to study with priority ranking\n"
        f"3. 🛠️  Hands-on practice exercises\n"
        f"4. 📖 Recommended resources (books, courses, platforms)\n"
        f"5. 🎯 Mock interview milestones\n"
        f"6. ✅ Success metrics — how to know you're ready\n"
        f"<|end|>\n<|assistant|>\n"
    )

    model    = _get_model()
    response = model.generate_text(prompt=prompt)
    return response.strip() if response else "Could not generate preparation plan."


def get_supported_roles() -> dict:
    """Return the supported domains and roles mapping."""
    return AGENT_INSTRUCTIONS["supported_domains"]


def get_difficulty_levels() -> dict:
    """Return the supported difficulty levels."""
    return AGENT_INSTRUCTIONS["difficulty_levels"]


def get_interview_styles() -> list:
    """Return the supported interview styles."""
    return AGENT_INSTRUCTIONS["interview_styles"]
