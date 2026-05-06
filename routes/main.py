from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from models import Resume, JobDescription, User
from extensions import db

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def home():
    total_users = User.query.filter_by(is_admin=False).count()
    total_resumes = Resume.query.count()
    total_jobs = JobDescription.query.count()
    top_resumes = Resume.query.filter(Resume.final_score > 0).order_by(Resume.final_score.desc()).limit(5).all()
    return render_template('main/home.html',
                           total_users=total_users,
                           total_resumes=total_resumes,
                           total_jobs=total_jobs,
                           top_resumes=top_resumes)

@main_bp.route('/dashboard')
@login_required
def dashboard():
    user_resumes = Resume.query.filter_by(user_id=current_user.id).order_by(Resume.uploaded_at.desc()).all()
    jobs = JobDescription.query.order_by(JobDescription.created_at.desc()).all()
    # Analytics data
    scores = [r.final_score * 100 for r in user_resumes if r.final_score > 0]
    avg_score = round(sum(scores) / len(scores), 1) if scores else 0
    best_score = round(max(scores), 1) if scores else 0
    processed = sum(1 for r in user_resumes if r.status == 'processed')
    return render_template('main/dashboard.html',
                           resumes=user_resumes,
                           jobs=jobs,
                           avg_score=avg_score,
                           best_score=best_score,
                           processed=processed)

@main_bp.route('/about')
def about():
    return render_template('main/about.html')
