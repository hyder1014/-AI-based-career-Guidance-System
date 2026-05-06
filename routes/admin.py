from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from functools import wraps
from models import User, Resume, JobDescription, AnalysisResult, SystemLog
from extensions import db
from datetime import datetime, timedelta
from sqlalchemy import func
import json

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    total_users = User.query.filter_by(is_admin=False).count()
    total_resumes = Resume.query.count()
    total_jobs = JobDescription.query.count()
    processed = Resume.query.filter_by(status='processed').count()
    avg_score_row = db.session.query(func.avg(Resume.final_score)).scalar() or 0
    avg_score = round(float(avg_score_row) * 100, 1)

    recent_users = User.query.filter_by(is_admin=False).order_by(User.created_at.desc()).limit(5).all()
    recent_resumes = Resume.query.order_by(Resume.uploaded_at.desc()).limit(8).all()

    # Resumes uploaded – last 7 days
    days_labels, days_counts = [], []
    for i in range(6, -1, -1):
        day = datetime.utcnow() - timedelta(days=i)
        start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        end   = day.replace(hour=23, minute=59, second=59)
        cnt = Resume.query.filter(Resume.uploaded_at >= start, Resume.uploaded_at <= end).count()
        days_labels.append(day.strftime('%b %d'))
        days_counts.append(cnt)

    # Score distribution
    score_buckets = {'0-20': 0, '21-40': 0, '41-60': 0, '61-80': 0, '81-100': 0}
    for r in Resume.query.all():
        s = (r.final_score or 0) * 100
        if s <= 20: score_buckets['0-20'] += 1
        elif s <= 40: score_buckets['21-40'] += 1
        elif s <= 60: score_buckets['41-60'] += 1
        elif s <= 80: score_buckets['61-80'] += 1
        else: score_buckets['81-100'] += 1

    # Per job analysis
    jobs = JobDescription.query.all()
    job_labels = [j.title[:20] for j in jobs]
    job_counts = [Resume.query.filter_by(job_id=j.id).count() for j in jobs]
    job_avg_scores = []
    for j in jobs:
        avg = db.session.query(func.avg(Resume.final_score)).filter_by(job_id=j.id).scalar() or 0
        job_avg_scores.append(round(float(avg) * 100, 1))

    # Skill frequency across all resumes
    skill_counter = {}
    for r in Resume.query.all():
        for sk in r.get_skills_list():
            skill_counter[sk] = skill_counter.get(sk, 0) + 1
    top_skills = sorted(skill_counter.items(), key=lambda x: x[1], reverse=True)[:12]
    skill_labels = [s[0] for s in top_skills]
    skill_counts_list = [s[1] for s in top_skills]

    # File type distribution
    file_types = {}
    for r in Resume.query.all():
        ft = r.file_type.upper()
        file_types[ft] = file_types.get(ft, 0) + 1

    return render_template('admin/dashboard.html',
        total_users=total_users, total_resumes=total_resumes,
        total_jobs=total_jobs, processed=processed, avg_score=avg_score,
        recent_users=recent_users, recent_resumes=recent_resumes,
        days_labels=days_labels, days_counts=days_counts,
        score_buckets=score_buckets,
        job_labels=job_labels, job_counts=job_counts,
        job_avg_scores=job_avg_scores,
        skill_labels=skill_labels, skill_counts_list=skill_counts_list,
        file_types=file_types
    )


@admin_bp.route('/users')
@login_required
@admin_required
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    user_data = []
    for u in all_users:
        resume_count = Resume.query.filter_by(user_id=u.id).count()
        user_data.append({'user': u, 'resume_count': resume_count})
    return render_template('admin/users.html', user_data=user_data)


@admin_bp.route('/resumes')
@login_required
@admin_required
def resumes():
    all_resumes = Resume.query.order_by(Resume.uploaded_at.desc()).all()
    return render_template('admin/resumes.html', resumes=all_resumes)


@admin_bp.route('/analytics')
@login_required
@admin_required
def analytics():
    resumes = Resume.query.filter_by(status='processed').all()
    # Similarity score trend
    sim_scores = [round(r.similarity_score * 100, 1) for r in resumes]
    ml_scores  = [round(r.ml_score * 100, 1) for r in resumes]
    final_scores = [round(r.final_score * 100, 1) for r in resumes]
    resume_ids = [r.id for r in resumes]

    # Experience distribution
    exp_buckets = {'0-1 yr': 0, '1-3 yrs': 0, '3-5 yrs': 0, '5-10 yrs': 0, '10+ yrs': 0}
    for r in resumes:
        e = r.years_experience or 0
        if e < 1: exp_buckets['0-1 yr'] += 1
        elif e < 3: exp_buckets['1-3 yrs'] += 1
        elif e < 5: exp_buckets['3-5 yrs'] += 1
        elif e < 10: exp_buckets['5-10 yrs'] += 1
        else: exp_buckets['10+ yrs'] += 1

    # Top candidates
    top_candidates = Resume.query.filter(Resume.final_score > 0)\
        .order_by(Resume.final_score.desc()).limit(10).all()

    # Model performance metrics (computed from real data)
    scores_arr = [r.final_score for r in resumes]
    if scores_arr:
        import statistics
        mean_score = statistics.mean(scores_arr)
        stdev_score = statistics.stdev(scores_arr) if len(scores_arr) > 1 else 0
    else:
        mean_score, stdev_score = 0, 0

    # Precision-Recall approximation
    thresholds = [i / 10 for i in range(1, 11)]
    precision_vals, recall_vals = [], []
    high_qual = [r for r in resumes if r.final_score >= 0.6]
    for t in thresholds:
        predicted_pos = [r for r in resumes if r.final_score >= t]
        tp = sum(1 for r in predicted_pos if r.final_score >= 0.6)
        fp = len(predicted_pos) - tp
        fn = len(high_qual) - tp
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0
        rec  = tp / (tp + fn) if (tp + fn) > 0 else 0
        precision_vals.append(round(prec, 2))
        recall_vals.append(round(rec, 2))

    return render_template('admin/analytics.html',
        resumes=resumes, resume_ids=resume_ids,
        sim_scores=sim_scores, ml_scores=ml_scores, final_scores=final_scores,
        exp_buckets=exp_buckets, top_candidates=top_candidates,
        mean_score=round(mean_score * 100, 1),
        stdev_score=round(stdev_score * 100, 1),
        thresholds=[int(t * 100) for t in thresholds],
        precision_vals=precision_vals, recall_vals=recall_vals
    )


@admin_bp.route('/reports')
@login_required
@admin_required
def reports():
    total_users = User.query.filter_by(is_admin=False).count()
    total_resumes = Resume.query.count()
    total_jobs = JobDescription.query.count()
    processed = Resume.query.filter_by(status='processed').count()

    # Monthly upload trend (last 6 months)
    monthly_labels, monthly_counts = [], []
    for i in range(5, -1, -1):
        month_start = datetime.utcnow().replace(day=1) - timedelta(days=30 * i)
        month_end   = month_start + timedelta(days=30)
        cnt = Resume.query.filter(
            Resume.uploaded_at >= month_start,
            Resume.uploaded_at < month_end
        ).count()
        monthly_labels.append(month_start.strftime('%b %Y'))
        monthly_counts.append(cnt)

    # Score ranges classification
    high   = Resume.query.filter(Resume.final_score >= 0.7).count()
    medium = Resume.query.filter(Resume.final_score >= 0.4, Resume.final_score < 0.7).count()
    low    = Resume.query.filter(Resume.final_score < 0.4).count()

    # Top performing jobs
    jobs = JobDescription.query.all()
    job_report = []
    for j in jobs:
        job_resumes = Resume.query.filter_by(job_id=j.id, status='processed').all()
        if job_resumes:
            avg = sum(r.final_score for r in job_resumes) / len(job_resumes)
            job_report.append({
                'title': j.title,
                'count': len(job_resumes),
                'avg_score': round(avg * 100, 1),
                'top_score': round(max(r.final_score for r in job_resumes) * 100, 1)
            })
    job_report.sort(key=lambda x: x['avg_score'], reverse=True)

    return render_template('admin/reports.html',
        total_users=total_users, total_resumes=total_resumes,
        total_jobs=total_jobs, processed=processed,
        monthly_labels=monthly_labels, monthly_counts=monthly_counts,
        high=high, medium=medium, low=low,
        job_report=job_report
    )


@admin_bp.route('/user/toggle-admin/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def toggle_admin(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('Cannot modify your own admin status.', 'danger')
    else:
        user.is_admin = not user.is_admin
        db.session.commit()
        flash(f'User {user.username} admin status updated.', 'success')
    return redirect(url_for('admin.users'))


@admin_bp.route('/user/delete/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('Cannot delete your own account.', 'danger')
    else:
        db.session.delete(user)
        db.session.commit()
        flash(f'User {user.username} deleted.', 'success')
    return redirect(url_for('admin.users'))
