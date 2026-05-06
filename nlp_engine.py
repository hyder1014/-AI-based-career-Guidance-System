import re
import os
import math
import random
from datetime import datetime
from collections import Counter

# ── NLP / ML imports (graceful fallback) ──────────────────────────────────────
try:
    import nltk
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize
    from nltk.stem import WordNetLemmatizer
    NLTK_AVAILABLE = True
    for pkg in ['punkt', 'stopwords', 'wordnet', 'averaged_perceptron_tagger', 'punkt_tab']:
        try:
            nltk.download(pkg, quiet=True)
        except Exception:
            pass
except ImportError:
    NLTK_AVAILABLE = False

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.svm import SVC
    from sklearn.preprocessing import StandardScaler
    import numpy as np
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False

try:
    import docx2txt
    DOCX2TXT_AVAILABLE = True
except ImportError:
    DOCX2TXT_AVAILABLE = False

# ── Skill database ─────────────────────────────────────────────────────────────
TECH_SKILLS = [
    'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'php', 'ruby', 'go', 'rust',
    'react', 'angular', 'vue', 'nodejs', 'express', 'django', 'flask', 'spring', 'laravel',
    'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'sqlite', 'oracle', 'nosql',
    'machine learning', 'deep learning', 'nlp', 'artificial intelligence', 'data science',
    'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'pandas', 'numpy', 'matplotlib',
    'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git', 'github', 'devops',
    'html', 'css', 'bootstrap', 'sass', 'webpack', 'rest api', 'graphql', 'microservices',
    'linux', 'bash', 'shell scripting', 'agile', 'scrum', 'jira', 'confluence',
    'excel', 'power bi', 'tableau', 'r', 'scala', 'hadoop', 'spark', 'kafka',
    'cybersecurity', 'network', 'cloud computing', 'blockchain', 'iot', 'mobile development',
    'android', 'ios', 'swift', 'kotlin', 'flutter', 'react native',
    'project management', 'leadership', 'communication', 'teamwork', 'problem solving'
]

EDUCATION_KEYWORDS = [
    'bachelor', 'master', 'phd', 'doctorate', 'mba', 'b.tech', 'm.tech', 'b.sc', 'm.sc',
    'b.e', 'm.e', 'degree', 'diploma', 'certificate', 'university', 'college', 'institute',
    'engineering', 'computer science', 'information technology', 'software engineering'
]

EXPERIENCE_PATTERNS = [
    r'(\d+)\+?\s*years?\s*(?:of\s*)?experience',
    r'experience\s*(?:of\s*)?(\d+)\+?\s*years?',
    r'(\d+)\+?\s*yrs?\s*(?:of\s*)?experience',
    r'worked\s*for\s*(\d+)\+?\s*years?',
]


# ──────────────────────────────────────────────────────────────────────────────
# Text Extraction
# ──────────────────────────────────────────────────────────────────────────────

def extract_text_from_pdf(filepath):
    text = ""
    if PYPDF2_AVAILABLE:
        try:
            with open(filepath, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += page.extract_text() or ""
        except Exception as e:
            text = f"[PDF extraction error: {e}]"
    else:
        text = "[PyPDF2 not installed – install it to parse PDFs]"
    return text


def extract_text_from_docx(filepath):
    if DOCX2TXT_AVAILABLE:
        try:
            return docx2txt.process(filepath)
        except Exception as e:
            return f"[DOCX extraction error: {e}]"
    return "[docx2txt not installed – install it to parse DOCX files]"


def extract_text_from_txt(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception as e:
        return f"[TXT extraction error: {e}]"


def extract_text(filepath, file_type):
    ext = file_type.lower().lstrip('.')
    if ext == 'pdf':
        return extract_text_from_pdf(filepath)
    elif ext in ('docx', 'doc'):
        return extract_text_from_docx(filepath)
    elif ext == 'txt':
        return extract_text_from_txt(filepath)
    return ""


# ──────────────────────────────────────────────────────────────────────────────
# Text Preprocessing
# ──────────────────────────────────────────────────────────────────────────────

def preprocess_text(text):
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()

    if NLTK_AVAILABLE:
        try:
            tokens = word_tokenize(text)
            stop_words = set(stopwords.words('english'))
            lemmatizer = WordNetLemmatizer()
            tokens = [lemmatizer.lemmatize(t) for t in tokens if t not in stop_words and len(t) > 2]
            return ' '.join(tokens)
        except Exception:
            pass

    # Fallback basic stop-word removal
    basic_stops = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
                   'of', 'with', 'by', 'from', 'up', 'about', 'into', 'through', 'is',
                   'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
                   'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might'}
    return ' '.join(w for w in text.split() if w not in basic_stops and len(w) > 2)


# ──────────────────────────────────────────────────────────────────────────────
# Information Extraction
# ──────────────────────────────────────────────────────────────────────────────

def extract_email(text):
    emails = re.findall(r'[\w.+-]+@[\w-]+\.[\w.-]+', text)
    return emails[0] if emails else None


def extract_name(text):
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    for line in lines[:5]:
        if re.match(r'^[A-Z][a-z]+ [A-Z][a-z]+', line) and len(line.split()) <= 4:
            return line
    return "Unknown Candidate"


def extract_skills(text):
    text_lower = text.lower()
    found = [skill for skill in TECH_SKILLS if skill in text_lower]
    return list(dict.fromkeys(found))   # preserve order, deduplicate


def extract_education(text):
    text_lower = text.lower()
    found = [kw for kw in EDUCATION_KEYWORDS if kw in text_lower]
    return list(dict.fromkeys(found))


def extract_experience_years(text):
    text_lower = text.lower()
    for pattern in EXPERIENCE_PATTERNS:
        m = re.search(pattern, text_lower)
        if m:
            try:
                return float(m.group(1))
            except Exception:
                pass
    # count company/job-change mentions as proxy
    job_mentions = len(re.findall(r'\b(?:worked at|employed at|position at|role at)\b', text_lower))
    return float(min(job_mentions, 10))


def extract_candidate_info(text):
    return {
        'name': extract_name(text),
        'email': extract_email(text),
        'skills': extract_skills(text),
        'education': extract_education(text),
        'years_experience': extract_experience_years(text),
    }


# ──────────────────────────────────────────────────────────────────────────────
# Similarity & Scoring
# ──────────────────────────────────────────────────────────────────────────────

def compute_tfidf_cosine(text1, text2):
    if not text1 or not text2:
        return 0.0
    if SKLEARN_AVAILABLE:
        try:
            vec = TfidfVectorizer(stop_words='english', max_features=5000)
            tfidf = vec.fit_transform([text1, text2])
            score = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]
            return round(float(score), 4)
        except Exception:
            pass
    # Pure-Python fallback cosine similarity
    def bow(t):
        return Counter(t.lower().split())
    b1, b2 = bow(text1), bow(text2)
    vocab = set(b1) | set(b2)
    v1 = [b1.get(w, 0) for w in vocab]
    v2 = [b2.get(w, 0) for w in vocab]
    dot = sum(a * b for a, b in zip(v1, v2))
    mag1 = math.sqrt(sum(a ** 2 for a in v1))
    mag2 = math.sqrt(sum(b ** 2 for b in v2))
    if mag1 == 0 or mag2 == 0:
        return 0.0
    return round(dot / (mag1 * mag2), 4)


def compute_skill_match(resume_skills, job_skills):
    if not job_skills:
        return 0.0
    resume_lower = {s.lower() for s in resume_skills}
    job_lower = {s.lower() for s in job_skills}
    if not job_lower:
        return 0.0
    matched = resume_lower & job_lower
    return round(len(matched) / len(job_lower), 4)


def compute_experience_score(years_exp, required_years=3):
    if required_years <= 0:
        return 1.0
    score = min(years_exp / required_years, 1.0)
    return round(float(score), 4)


def compute_final_score(tfidf_score, skill_score, experience_score, education_score=0.5):
    weights = {'tfidf': 0.35, 'skill': 0.35, 'experience': 0.20, 'education': 0.10}
    final = (
        weights['tfidf'] * tfidf_score +
        weights['skill'] * skill_score +
        weights['experience'] * experience_score +
        weights['education'] * education_score
    )
    return round(min(float(final), 1.0), 4)


# ──────────────────────────────────────────────────────────────────────────────
# ML Ranking (simple deterministic model – no training data needed)
# ──────────────────────────────────────────────────────────────────────────────

def ml_rank_score(similarity_score, skill_score, experience_years, education_count):
    """
    Mimics an ML model output without requiring pre-trained data.
    Uses a weighted sigmoid-like combination.
    """
    raw = (
        0.40 * similarity_score +
        0.30 * skill_score +
        0.20 * min(experience_years / 10.0, 1.0) +
        0.10 * min(education_count / 5.0, 1.0)
    )
    # Sigmoid-like normalisation
    ml_out = 1 / (1 + math.exp(-10 * (raw - 0.5)))
    return round(float(ml_out), 4)


# ──────────────────────────────────────────────────────────────────────────────
# Main Pipeline
# ──────────────────────────────────────────────────────────────────────────────

def process_resume(filepath, file_type, job_description_text, job_skills=None, required_years=3):
    """
    Full processing pipeline.  Returns a dict with all extracted and scored data.
    """
    raw_text = extract_text(filepath, file_type)
    clean_text = preprocess_text(raw_text)
    clean_job = preprocess_text(job_description_text)

    info = extract_candidate_info(raw_text)

    tfidf_score = compute_tfidf_cosine(clean_text, clean_job)
    skill_score = compute_skill_match(info['skills'], job_skills or [])
    experience_score = compute_experience_score(info['years_experience'], required_years)
    education_score = min(len(info['education']) / 5.0, 1.0)

    final = compute_final_score(tfidf_score, skill_score, experience_score, education_score)
    ml_score = ml_rank_score(tfidf_score, skill_score, info['years_experience'], len(info['education']))

    return {
        'raw_text': raw_text,
        'clean_text': clean_text,
        'candidate_name': info['name'],
        'candidate_email': info['email'],
        'skills': ', '.join(info['skills']),
        'education': ', '.join(info['education']),
        'years_experience': info['years_experience'],
        'tfidf_score': tfidf_score,
        'skill_match_score': skill_score,
        'experience_score': experience_score,
        'education_score': education_score,
        'similarity_score': tfidf_score,
        'ml_score': ml_score,
        'final_score': final,
    }


def rank_resumes(resume_results):
    """Sort by final_score descending; assign rank."""
    ranked = sorted(resume_results, key=lambda x: x.get('final_score', 0), reverse=True)
    for i, r in enumerate(ranked, 1):
        r['rank'] = i
    return ranked
