# 🤖 AI Interview Trainer Agent
### Powered by IBM Watsonx.ai · Granite 3.3 · Flask · Bootstrap 5

An intelligent, AI-powered interview preparation platform that helps candidates ace their technical, HR, and behavioral interviews using IBM Granite language models.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 **AI Chat Coach** | Real-time conversational interview coaching powered by IBM Granite 3.3 |
| ❓ **Question Generator** | Auto-generate tailored interview questions by role, domain & style |
| 📊 **Answer Assessment** | Submit your answers and get scored AI feedback with improvement tips |
| ⭐ **Model Answers** | See ideal structured answers for any interview question |
| 📅 **Prep Plan Generator** | Get a personalised study roadmap with day-by-day schedule |
| 📈 **Progress Dashboard** | Track questions practiced, session duration, and readiness score |
| 🌙 **Dark / Light Mode** | Full theme toggle with glassmorphism design |
| 📱 **Fully Responsive** | Optimised for desktop, tablet, and mobile |

---

## 🗂️ Project Structure

```
Interview Training Agent/
├── app.py                  ← Flask application entry point & all API routes
├── agent.py                ← IBM Watsonx.ai integration + AGENT_INSTRUCTIONS
├── requirements.txt        ← Python dependencies
├── env.example             ← Environment variable template (copy → .env)
├── Procfile                ← IBM Cloud / Heroku deployment command
├── templates/
│   └── index.html          ← Single-page app template (Jinja2)
├── static/
│   ├── css/
│   │   └── style.css       ← Full custom stylesheet (dark/light, glassmorphism)
│   └── js/
│       └── main.js         ← Frontend logic (chat, questions, assessment, dashboard)
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone / Download the project

```bash
git clone <your-repo-url>
cd "Interview Training Agent"
```

### 2. Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
# Copy the template
copy env.example .env       # Windows
cp env.example .env         # macOS/Linux

# Edit .env and fill in your credentials:
# IBM_API_KEY=<your IBM Cloud API key>
# IBM_PROJECT_ID=<your Watsonx project ID>
```

### 5. Run the application

```bash
python app.py
```

Open your browser at **http://localhost:5000**

---

## 🔑 IBM Cloud Setup

### Step 1 — Create an IBM Cloud Account
Visit [cloud.ibm.com](https://cloud.ibm.com) and create a free account.

### Step 2 — Get your IBM Cloud API Key
1. Go to **Manage → Access (IAM) → API Keys**
2. Click **Create an IBM Cloud API key**
3. Copy the key and paste it in your `.env` as `IBM_API_KEY`

### Step 3 — Create a Watsonx.ai Project
1. Visit [watsonx.ai](https://dataplatform.cloud.ibm.com/wx/home)
2. Click **New Project → Create an empty project**
3. Go to **Manage → General** to copy your **Project ID**
4. Paste it in `.env` as `IBM_PROJECT_ID`

### Step 4 — Associate a Watson Machine Learning service
1. In your project, go to **Manage → Services & Integrations**
2. Add a **Watson Machine Learning** service instance (Lite tier is free)

---

## ⚙️ AGENT_INSTRUCTIONS Customisation

Open [`agent.py`](agent.py) and modify the `AGENT_INSTRUCTIONS` dictionary:

```python
AGENT_INSTRUCTIONS = {
    # Change the agent's persona
    "agent_persona": "You are a strict technical interviewer at a FAANG company...",

    # Adjust difficulty
    "default_difficulty": "advanced",

    # Change response tone
    "response_tone": "formal",  # formal | professional_yet_friendly | casual | motivational

    # Toggle feedback components
    "feedback_style": {
        "show_model_answers":       True,
        "show_improvement_tips":    True,
        "show_confidence_tips":     True,
        "show_follow_up_questions": True,
        "show_common_mistakes":     True,
        "score_responses":          True,
        "include_industry_insights": True,
    },

    # Add custom roles
    "supported_domains": {
        "My Custom Domain": ["Custom Role 1", "Custom Role 2"],
        # ... existing domains
    },
}
```

---

## 🌐 IBM Cloud Deployment (Cloud Foundry)

### Prerequisites
- IBM Cloud CLI: [ibmcloud.com/cli](https://cloud.ibm.com/docs/cli)
- Cloud Foundry plugin: `ibmcloud cf install-plugin`

### Deploy

```bash
# Login
ibmcloud login --sso

# Target your org/space
ibmcloud target --cf

# Push the app
ibmcloud cf push interview-trainer \
  --buildpack python_buildpack \
  -m 512M \
  -k 1G

# Set environment variables (never commit .env to git)
ibmcloud cf set-env interview-trainer IBM_API_KEY "your-key"
ibmcloud cf set-env interview-trainer IBM_PROJECT_ID "your-project-id"
ibmcloud cf set-env interview-trainer IBM_WATSONX_URL "https://us-south.ml.cloud.ibm.com"
ibmcloud cf set-env interview-trainer FLASK_SECRET_KEY "your-secret-key"

# Restart the app to pick up env vars
ibmcloud cf restart interview-trainer
```

### manifest.yml (optional Cloud Foundry manifest)

```yaml
applications:
  - name: interview-trainer
    memory: 512M
    disk_quota: 1G
    buildpacks:
      - python_buildpack
    command: gunicorn -w 2 -b 0.0.0.0:$PORT app:app
    env:
      FLASK_DEBUG: false
```

---

## 🐳 Docker Deployment

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:5000", "app:app"]
```

```bash
docker build -t interview-trainer .
docker run -p 5000:5000 \
  -e IBM_API_KEY=your-key \
  -e IBM_PROJECT_ID=your-project-id \
  interview-trainer
```

---

## 🔌 API Reference

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Serve the SPA |
| `/api/profile` | POST | Update candidate profile |
| `/api/chat` | POST | Chat with the AI agent |
| `/api/generate-questions` | POST | Generate interview questions |
| `/api/model-answer` | POST | Get model answer for a question |
| `/api/assess-response` | POST | Evaluate candidate's answer |
| `/api/prep-plan` | POST | Generate preparation plan |
| `/api/history` | GET | Get session history |
| `/api/reset` | POST | Reset session |
| `/api/config` | GET | Get agent configuration |

---

## 🛡️ Security Notes

- Never commit `.env` to version control — add it to `.gitignore`
- Rotate your IBM Cloud API key periodically
- Set a strong `FLASK_SECRET_KEY` in production
- The app runs with `FLASK_DEBUG=False` in production by default

---

## 📦 Tech Stack

| Component | Technology |
|---|---|
| **AI Model** | IBM Granite 3.3 8B Instruct |
| **AI Platform** | IBM Watsonx.ai |
| **Backend** | Python 3.11 · Flask 3.0 |
| **Frontend** | Bootstrap 5.3 · Vanilla JS |
| **Markdown** | marked.js |
| **Icons** | Bootstrap Icons |
| **Fonts** | Inter · JetBrains Mono |
| **Deployment** | IBM Cloud Foundry / Docker |

---

## 📄 License

MIT — free to use, modify, and deploy.
