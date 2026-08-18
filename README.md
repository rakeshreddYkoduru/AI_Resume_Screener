# 🎯 AI Resume Scanner & ATS Optimizer

An AI-powered web application built with **Streamlit** and **Google Gemini** that parses resumes (PDF/DOCX), evaluates them against target job descriptions, generates ATS match scores, performs detailed keyword & skill gap analysis, and provides actionable recommendations for resume optimization.

---

## 🚀 Features

1. **Multi-Format Resume Parsing**: Supports PDF (`pdfplumber`) and DOCX (`python-docx`) with robust error handling for encrypted/unreadable files.
2. **AI-Powered Deep Semantic Analysis**: Powered by Google's `gemini-3.6-flash` (or `gemini-2.0-flash` / `gemini-1.5-pro`).
3. **Interactive ATS Analytics Dashboard**:
   - **Overall Match Score (0–100%)** with visual score ring.
   - **Section-by-Section Scores**: Experience, Education, Skills, Formatting, Keyword Density.
   - **Matched vs. Missing Keywords**: Color-coded pill views with detailed context.
   - **Skill Gap Analysis**: Technical skills, soft skills, and certifications breakdown.
   - **Prioritized Recommendations**: High/Medium/Low priority actionable feedback.
   - **AI-Optimized Professional Summary**: Tailored rewritten summary ready for copy-pasting.
4. **Exportable Audit Report**: Download full detailed report in Markdown or Plain Text.

---

## 🛠️ Installation & Setup

### 1. Clone & Navigate to Project Directory
```bash
cd C:\Users\dell\.gemini\antigravity-ide\scratch\ats-optimizer
```

### 2. Set Up Virtual Environment & Install Dependencies
```bash
python -m venv .venv
# On Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# On macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure API Key
Create a `.env` file from `.env.example`:
```env
GEMINI_API_KEY=your_actual_google_gemini_api_key
```

---

## 🏃 Running the Application

Launch the Streamlit app:
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## 📁 Project Structure

```
ats-optimizer/
├── app.py              # Main Streamlit web application & UI components
├── utils.py            # PDF/DOCX parsing, Gemini API engine, Markdown report generator
├── requirements.txt    # Required Python packages
├── .env.example        # Environment variable template
└── README.md           # Documentation
```
