import os
import uuid
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import Resume, JobDescription, AnalysisResult, SystemLog
from extensions import db
from nlp_engine import process_resume, rank_resumes, extract_skills
from datetime import datetime

resume_bp = Blueprint('resume', __name__)

ALLOWED = {'pdf', 'docx', 'doc', 'txt'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED


@resume_bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    jobs = JobDescription.query.order_by(JobDescription.created_at.desc()).all()
    if request.method == 'POST':
        job_id = request.form.get('job_id')
        files = request.files.getlist('resumes')
        if not job_id:
            flash('Please select a job description.', 'danger')
            return render_template('resume/upload.html', jobs=jobs)
        if not files or all(f.filename == '' for f in files):
            flash('Please select at least one resume file.', 'danger')
            return render_template('resume/upload.html', jobs=jobs)

        job = JobDescription.query.get(job_id)
        if not job:
            flash('Invalid job description selected.', 'danger')
            return render_template('resume/upload.html', jobs=jobs)

        upload_dir = current_app.config['UPLOAD_FOLDER']
        os.makedirs(upload_dir, exist_ok=True)
        uploaded_count = 0

        for file in files:
            if file and allowed_file(file.filename):
                ext = file.filename.rsplit('.', 1)[1].lower()
                unique_name = f"{uuid.uuid4().hex}.{ext}"
                filepath = os.path.join(upload_dir, unique_name)
                file.save(filepath)

                result = process_resume(
                    filepath=filepath,
                    file_type=ext,
                    job_description_text=job.description,
                    job_skills=job.get_skills_list(),
                    required_years=3
                )

                resume = Resume(
                    user_id=current_user.id,
                    job_id=job.id,
                    filename=unique_name,
                    original_filename=secure_filename(file.filename),
                    file_type=ext,
                    candidate_name=result['candidate_name'],
                    candidate_email=result['candidate_email'],
                    extracted_text=result['raw_text'][:5000],
                    skills=result['skills'],
                    education=result['education'],
                    years_experience=result['years_experience'],
                    similarity_score=result['similarity_score'],
                    ml_score=result['ml_score'],
                    final_score=result['final_score'],
                    status='processed',
                    processed_at=datetime.utcnow()
                )
                db.session.add(resume)
                db.session.flush()  # get resume.id

                analysis = AnalysisResult(
                    resume_id=resume.id,
                    job_id=job.id,
                    tfidf_score=result['tfidf_score'],
                    cosine_score=result['tfidf_score'],
                    semantic_score=result['similarity_score'],
                    skill_match_score=result['skill_match_score'],
                    experience_score=result['experience_score'],
                    education_score=result['education_score'],
                    algorithm_used='TF-IDF + Skill Match + ML Score'
                )
                db.session.add(analysis)
                uploaded_count += 1

        if uploaded_count > 0:
            # Re-rank all resumes for this job
            all_resumes = Resume.query.filter_by(job_id=job.id, status='processed').all()
            results_list = [{'id': r.id, 'final_score': r.final_score} for r in all_resumes]
            ranked = rank_resumes(results_list)
            rank_map = {r['id']: r['rank'] for r in ranked}
            for r in all_resumes:
                r.rank = rank_map.get(r.id, 0)
            db.session.commit()
            flash(f'Successfully uploaded and processed {uploaded_count} resume(s)!', 'success')
            return redirect(url_for('resume.results', job_id=job_id))
        else:
            flash('No valid files were uploaded. Allowed: PDF, DOCX, TXT', 'warning')

    return render_template('resume/upload.html', jobs=jobs)


@resume_bp.route('/results/<int:job_id>')
@login_required
def results(job_id):
    job = JobDescription.query.get_or_404(job_id)
    resumes = Resume.query.filter_by(job_id=job_id, status='processed')\
                          .order_by(Resume.rank.asc()).all()
    # Build chart data
    names = [r.candidate_name or r.original_filename for r in resumes[:10]]
    scores = [round(r.final_score * 100, 1) for r in resumes[:10]]
    sim_scores = [round(r.similarity_score * 100, 1) for r in resumes[:10]]
    ml_scores = [round(r.ml_score * 100, 1) for r in resumes[:10]]

    # Skill frequency
    skill_counter = {}
    for r in resumes:
        for sk in r.get_skills_list():
            skill_counter[sk] = skill_counter.get(sk, 0) + 1
    top_skills = sorted(skill_counter.items(), key=lambda x: x[1], reverse=True)[:10]
    skill_labels = [s[0] for s in top_skills]
    skill_counts = [s[1] for s in top_skills]

    # Score distribution buckets
    buckets = {'0-20': 0, '21-40': 0, '41-60': 0, '61-80': 0, '81-100': 0}
    for r in resumes:
        s = r.final_score * 100
        if s <= 20: buckets['0-20'] += 1
        elif s <= 40: buckets['21-40'] += 1
        elif s <= 60: buckets['41-60'] += 1
        elif s <= 80: buckets['61-80'] += 1
        else: buckets['81-100'] += 1

    return render_template('resume/results.html',
                           job=job, resumes=resumes,
                           names=names, scores=scores,
                           sim_scores=sim_scores, ml_scores=ml_scores,
                           skill_labels=skill_labels, skill_counts=skill_counts,
                           dist_labels=list(buckets.keys()),
                           dist_values=list(buckets.values()))


@resume_bp.route('/detail/<int:resume_id>')
@login_required
def detail(resume_id):
    resume = Resume.query.get_or_404(resume_id)
    analysis = AnalysisResult.query.filter_by(resume_id=resume_id).first()
    job = resume.job
    job_skills = job.get_skills_list() if job else []
    resume_skills = resume.get_skills_list()
    matched_skills = list(set(s.lower() for s in resume_skills) & set(s.lower() for s in job_skills))
    missing_skills = list(set(s.lower() for s in job_skills) - set(s.lower() for s in resume_skills))
    return render_template('resume/detail.html',
                           resume=resume, analysis=analysis, job=job,
                           matched_skills=matched_skills,
                           missing_skills=missing_skills)


@resume_bp.route('/jobs/create', methods=['GET', 'POST'])
@login_required
def create_job():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        required_skills = request.form.get('required_skills', '').strip()
        experience_level = request.form.get('experience_level', '').strip()
        if not title or not description:
            flash('Title and description are required.', 'danger')
            return render_template('resume/create_job.html')
        job = JobDescription(
            title=title,
            description=description,
            required_skills=required_skills,
            experience_level=experience_level,
            created_by=current_user.id
        )
        db.session.add(job)
        db.session.commit()
        flash('Job description created successfully!', 'success')
        return redirect(url_for('resume.upload'))
    return render_template('resume/create_job.html')


@resume_bp.route('/jobs')
@login_required
def jobs():
    all_jobs = JobDescription.query.order_by(JobDescription.created_at.desc()).all()
    return render_template('resume/jobs.html', jobs=all_jobs)
