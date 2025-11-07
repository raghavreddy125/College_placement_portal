import os
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from datetime import datetime
from backend.extensions import db
from backend.models import Application, PlacementDrive
from backend.ai.parser import parse_resume
from backend.ai.scoring import compute_job_fit

placement_bp = Blueprint('placement', __name__)

ALLOWED_EXTENSIONS = {'pdf', 'docx'}


def allowed_file(filename):
    """Check if the uploaded file is an allowed type"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# --------------------------------------------------
# ✅ 1️⃣ CREATE NEW PLACEMENT DRIVE (TPO only)
# --------------------------------------------------
@placement_bp.route('/create', methods=['POST'])
def create_drive():
    data = request.get_json()
    company_name = data.get('company_name')
    job_role = data.get('job_role')
    description = data.get('description')
    eligibility_criteria = data.get('eligibility_criteria')
    ctc = data.get('ctc')
    deadline = datetime.strptime(data.get('deadline'), "%Y-%m-%d")

    drive = PlacementDrive(
        company_name=company_name,
        job_role=job_role,
        description=description,
        eligibility_criteria=eligibility_criteria,
        ctc=ctc,
        deadline=deadline,
        created_by=1  # assuming TPO ID 1 for now
    )
    db.session.add(drive)
    db.session.commit()

    return jsonify({"message": "Placement Drive Created ✅"}), 201


# --------------------------------------------------
# ✅ 2️⃣ GET ALL PLACEMENT DRIVES
# --------------------------------------------------
@placement_bp.route('/all', methods=['GET'])
def get_all_drives():
    drives = PlacementDrive.query.all()
    data = []
    for d in drives:
        data.append({
            "id": d.id,
            "company_name": d.company_name,
            "job_role": d.job_role,
            "eligibility": d.eligibility_criteria,
            "ctc": d.ctc,
            "deadline": d.deadline.strftime("%Y-%m-%d"),
        })
    return jsonify(data), 200


# --------------------------------------------------
# ✅ 3️⃣ UPLOAD RESUME + AI SCORE
# --------------------------------------------------
@placement_bp.route('/upload_resume', methods=['POST'])
def upload_resume():
    """Upload a resume, extract skills, and calculate AI job-fit score"""

    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['file']
    student_id = request.form.get('student_id')
    drive_id = request.form.get('drive_id')

    if not file or file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type. Upload PDF or DOCX only."}), 400

    # ✅ Get the instance path dynamically (works inside app context)
    upload_folder = os.path.join(current_app.instance_path, 'resumes')
    os.makedirs(upload_folder, exist_ok=True)

    # Save file safely
    filename = secure_filename(f"{student_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
    filepath = os.path.join(upload_folder, filename)
    file.save(filepath)

    # Parse resume and compute score
    parsed = parse_resume(filepath)
    resume_text = parsed["text"]
    extracted_skills = parsed["skills"]

    drive = PlacementDrive.query.get(drive_id)
    if not drive:
        return jsonify({"error": "Invalid drive ID"}), 404

    score = compute_job_fit(resume_text, drive.description or "")

    # Save to DB
    application = Application(
        student_id=student_id,
        drive_id=drive_id,
        resume_filename=filename,
        score=score
    )
    db.session.add(application)
    db.session.commit()

    return jsonify({
        "message": "Resume uploaded & analyzed successfully ✅",
        "student_id": student_id,
        "drive_id": drive_id,
        "extracted_skills": extracted_skills,
        "job_fit_score": score
    }), 201
