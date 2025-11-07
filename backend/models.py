from datetime import datetime
from .extensions import db
from flask_login import UserMixin

# ---------------------------
#  USER MODEL
# ---------------------------
class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student")  # student / hod / tpo
    department = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship: A user (student) can have many applications
    applications = db.relationship("Application", backref="student", lazy=True)

    def __repr__(self):
        return f"<User {self.name} ({self.role})>"


# ---------------------------
#  PLACEMENT DRIVE MODEL
# ---------------------------
class PlacementDrive(db.Model):
    __tablename__ = "placement_drives"

    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(120), nullable=False)
    job_role = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    eligibility_criteria = db.Column(db.Text)
    ctc = db.Column(db.String(50))
    deadline = db.Column(db.DateTime, nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"))  # TPO or HOD
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship: One drive can have multiple applications
    applications = db.relationship("Application", backref="drive", lazy=True)

    def __repr__(self):
        return f"<Drive {self.company_name} - {self.job_role}>"


# ---------------------------
#  APPLICATION MODEL
# ---------------------------
class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    drive_id = db.Column(db.Integer, db.ForeignKey("placement_drives.id"))
    status = db.Column(db.String(20), default="Applied")  # Applied, Shortlisted, Rejected, Hired
    resume_filename = db.Column(db.String(200))
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    score = db.Column(db.Float)  # AI-fit score (to be added later)

    def __repr__(self):
        return f"<Application Student={self.student_id} Drive={self.drive_id}>"
