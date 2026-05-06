# SmartHire — AI-Based Resume Screening & Ranking System

![Python](https://img.shields.io/badge/Python-3.12-blue?style=for-the-badge&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0.0-black?style=for-the-badge&logo=flask)
![SQLite](https://img.shields.io/badge/Database-SQLite-lightblue?style=for-the-badge&logo=sqlite)
![NLP](https://img.shields.io/badge/NLP-NLTK%20%7C%20spaCy-green?style=for-the-badge)
![ML](https://img.shields.io/badge/ML-scikit--learn-orange?style=for-the-badge&logo=scikit-learn)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

> An intelligent web application that automatically reads, scores, and ranks candidate resumes against job descriptions using AI and NLP — saving HR teams hours of manual screening.

---

# Table of Contents

- [About the Project](#about-the-project)
- [How It Works](#how-it-works)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Default Admin Login](#default-admin-login)
- [AI Scoring System](#ai-scoring-system)
- [License](#license)
- [Contact](#contact)

---

## 📖 About the Project

SmartHire: is an AI-powered resume screening system built with Flask. It allows HR admins to post job descriptions and automatically rank uploaded candidate resumes based on skill match, experience, education, and semantic similarity — all powered by NLP and Machine Learning.

---

## How It Works

```
Admin posts a Job Description
        ↓
Candidates register & upload Resumes (PDF / DOCX / TXT)
        ↓
AI Engine extracts: Name, Email, Skills, Education, Experience
        ↓
NLP scores each resume against the job description
        ↓
Admin sees ranked list of best candidates ✅
```

---

## ✨ Features

- 🔐 **User Authentication** — Secure register, login, logout
- 👔 **Admin Panel** — Post jobs, view and manage all resumes
- 📄 **Resume Upload** — Supports PDF, DOCX, and TXT formats
- 🤖 **Auto Extraction** — Extracts name, email, skills, education, experience
- 📊 **AI Scoring** — TF-IDF, cosine similarity, skill match, experience scoring
- 🏆 **Auto Ranking** — Candidates ranked by final AI score
- 📈 **Dashboard** — Visual overview of results
- 🗂️ **Job Management** — Create and manage multiple job postings
- 📝 **System Logs** — Tracks all user actions

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Python 3.12, Flask 3.0.0 |
| **Database** | SQLAlchemy, SQLite |
| **Authentication** | Flask-Login, Werkzeug |
| **Forms** | Flask-WTF, WTForms |
| **NLP** | NLTK, spaCy |
| **ML / Scoring** | scikit-learn, TF-IDF, Cosine Similarity |
| **PDF Parsing** | PyPDF2 |
| **DOCX Parsing** | docx2txt |
| **Data Processing** | pandas, numpy |
| **Visualization** | Plotly, Matplotlib, Seaborn |
| **Frontend** | HTML5, CSS3, JavaScript |

---

## 📁 Project Structure

```
SmartHire/
│
├── app.py                  # App factory, blueprints, auto admin creation
├── config.py               # Configuration (secret key, DB URI, upload folder)
├── extensions.py           # db and login_manager initialization
├── models.py               # User, JobDescription, Resume, AnalysisResult, SystemLog
├── nlp_engine.py           # Full NLP pipeline: extract → score → rank
├── requirements.txt        # All dependencies
│
├── routes/
│   ├── auth.py             # Register, Login, Logout
│   ├── main.py             # Home, Dashboard
│   ├── admin.py            # Job posting, resume management, rankings
│   └── resume.py           # Resume upload and processing
│
├── templates/              # HTML pages (Jinja2)
├── static/                 # CSS, JS, images
└── uploads/
    └── resumes/            # Uploaded resume files stored here
```

---

## 🚀 Getting Started

### Prerequisites
- [Python 3.12+](https://www.python.org/downloads/)
- [Git](https://git-scm.com/downloads)

### Installation

**1. Clone the repository:**
```bash
git clone https://github.com/hyder1014/-AI-based-career-Guidance-System.git
cd -AI-based-career-Guidance-System
```

**2. Create and activate virtual environment:**

Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

Mac/Linux:
```bash
python -m venv venv
source venv/bin/activate
```

**3. Install dependencies:**
```bash
pip install Flask==3.0.0 Flask-SQLAlchemy==3.1.1 Flask-Login==0.6.3 Flask-WTF==1.2.1 Werkzeug==3.0.1 scikit-learn==1.4.0 nltk==3.8.1 spacy==3.7.2 plotly==5.18.0 matplotlib==3.8.2 seaborn==0.13.0 python-dotenv==1.0.0 email-validator==2.1.0 WTForms==3.1.1 networkx==3.2.1 PyPDF2 docx2txt
pip install numpy --only-binary=:all:
pip install pandas --only-binary=:all:
```

**4. Run the app:**
```bash
python app.py
```

**5. Open in browser:**
```
http://127.0.0.1:5000
```

---

## 🔑 Default Admin Login

When the app runs for the first time, an admin account is created automatically:

| Field | Value |
|---|---|
| **Username** | `admin` |
| **Password** | `admin123` |
| **Email** | `admin@smarthire.com` |

> ⚠️ Change the password after first login for security.

---

## 🤖 AI Scoring System

Each resume is scored using a combination of:

| Score | Weight | What it Checks |
|---|---|---|
| **TF-IDF Cosine Similarity** | 35% | How closely resume text matches job description |
| **Skill Match Score** | 35% | How many required skills the candidate has |
| **Experience Score** | 20% | Years of experience vs required years |
| **Education Score** | 10% | Detected education keywords |

The final score determines the candidate's rank. The higher the score, the better the match ✅

---

## 📄 License

This project is licensed under the **MIT License**.

---

## 📬 Contact

**Mohammed Hyder**
- GitHub: [@hyder1014](https://github.com/hyder1014)
- Repository: [SmartHire - AI Resume Screening](https://github.com/hyder1014/-AI-based-career-Guidance-System)

---

⭐ **If you found this project helpful, please give it a star!** ⭐


