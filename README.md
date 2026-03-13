# 🧠 Adaptive Diagnostic Engine

An AI-powered adaptive GRE testing system that dynamically selects questions based on student performance using **Item Response Theory (IRT)**. Built with FastAPI, MongoDB Atlas, and OpenRouter AI.

---

## 📁 Project Structure

```
adaptive-engine/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI entry point
│   ├── database.py      # MongoDB async connection
│   ├── models.py        # Pydantic request/response schemas
│   ├── adaptive.py      # IRT algorithm core logic
│   ├── ai_insights.py   # AI study plan generation
│   └── routes/
│       ├── __init__.py
│       ├── session.py   # Session start & results endpoints
│       └── questions.py # Next question & answer submission
├── seed_data.py         # Seeds 20 GRE questions into MongoDB
├── requirements.txt
├── .env                 # Environment variables (never commit this)
└── README.md
```

---

## ⚙️ Setup Instructions (Windows)

### 1. Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/adaptive-engine.git
cd adaptive-engine
```

### 2. Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the root directory:
```
MONGO_URI=mongodb+srv://<username>:<password>@<cluster>.mongodb.net/adaptive_engine?appName=adaptive-engine
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxxxxxxxx
```

### 5. Seed the Database
```bash
python seed_data.py
```
Expected output:
```
✅ Inserted 20 questions into 'questions' collection.
✅ Indexes created on 'difficulty' and 'topic'.
✅ 'user_sessions' collection ready.
🎉 Phase 1 seeding complete!
```

### 6. Run the Server
```bash
uvicorn app.main:app --reload
```
Server runs at: `http://127.0.0.1:8000`
Interactive API docs at: `http://127.0.0.1:8000/docs`

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check |
| `POST` | `/session/start` | Start a new test session |
| `GET` | `/questions/next/{session_id}` | Get next adaptive question |
| `POST` | `/questions/submit` | Submit an answer |
| `GET` | `/session/{session_id}/result` | Get final results + AI study plan |

### Example Flow

**1. Start Session**
```bash
POST /session/start
{
  "user_id": "student_001"
}
```

**2. Submit Answer**
```bash
POST /questions/submit
{
  "session_id": "abc123",
  "question_id": "xyz789",
  "selected_answer": "x=2"
}
```

**3. Get Results**
```bash
GET /session/abc123/result
```

---

## 🧮 Adaptive Algorithm Logic

The system uses a **1-Parameter Logistic (1PL) Item Response Theory** model.

### Core Formula
```
P(correct) = 1 / (1 + e^(-(ability - difficulty)))
```

Where:
- `ability` = student's estimated proficiency (-3.0 to 3.0)
- `difficulty` = question difficulty (0.1 to 1.0, mapped to same scale)
- `P(correct)` = probability the student answers correctly

### Ability Update Rule
After each response, the student's ability is updated:
```python
# Correct answer → ability increases more if question was hard
ability += learning_rate * (1 - P)

# Incorrect answer → ability decreases more if question was easy
ability -= learning_rate * P
```

With `learning_rate = 0.3`, the system converges quickly over 10 questions.

### Question Selection
The next question is selected by finding the question whose difficulty is **closest to the student's current ability**, excluding already-answered questions. This is done via a MongoDB aggregation pipeline that computes `|difficulty - target_difficulty|` and sorts ascending.

### Why IRT?
- A correct answer on a hard question increases ability more than an easy one
- An incorrect answer on an easy question penalizes more than a hard one
- This produces a mathematically sound ability estimate, not just a random difficulty jump

---

## 🤖 AI Integration

After 10 questions, the student's performance data is sent to **OpenRouter AI** (model: `openai/gpt-oss-120b:free`) to generate a personalized 3-step study plan.

Data sent to the LLM includes:
- Final ability score
- Overall accuracy
- Topics answered correctly and incorrectly
- Maximum difficulty level reached

The study plan targets the student's specific weak topics with actionable advice.

---

## 🛠️ AI Log — How AI Tools Were Used

### What AI helped with:
- **Claude (claude.ai)** — Used to scaffold the entire project architecture, generate the 20 GRE seed questions with proper difficulty distribution, implement the IRT algorithm with correct mathematical formulas, write all FastAPI routes with proper error handling, and debug dependency version conflicts (httpx/openai proxy issue).

- **AI-generated code that worked perfectly**: MongoDB aggregation pipeline for closest-difficulty question selection, IRT ability update formula, Pydantic model schemas, async Motor database integration.

### Challenges AI couldn't fully solve:
- **Dependency conflicts**: The `openai` library had a breaking change with `httpx` proxies on newer Python versions. AI suggested downgrading versions but the real fix was rewriting `ai_insights.py` to use `httpx` directly, bypassing the openai SDK entirely.
- **DNS resolution on restricted networks**: MongoDB Atlas `mongodb+srv://` DNS lookup failed on certain ISP networks in India. Required manual DNS change to Google's `8.8.8.8` — AI identified the cause but the fix required manual OS-level network configuration.

---

## 📦 Tech Stack

- **Backend**: FastAPI + Uvicorn
- **Database**: MongoDB Atlas (Motor async driver)
- **AI**: OpenRouter API (gpt-oss-120b:free)
- **Algorithm**: 1PL Item Response Theory (IRT)
- **Language**: Python 3.12

---

## 📝 Notes

- The test ends after **10 questions**
- Starting difficulty is **0.5** (baseline)
- Ability score range: **-3.0 to 3.0**
- Question difficulty range: **0.1 to 1.0**
- Never commit your `.env` file to GitHub
