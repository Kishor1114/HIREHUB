from extensions import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash


class User(db.Model):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80), unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role          = db.Column(db.String(20), nullable=False)  # admin/company/student
    is_active     = db.Column(db.Boolean, default=True)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    student_profile = db.relationship('StudentProfile', backref='user',
                                      uselist=False, cascade='all, delete-orphan')
    company_profile = db.relationship('CompanyProfile', backref='user',
                                      uselist=False, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id, 'username': self.username, 'email': self.email,
            'role': self.role, 'is_active': self.is_active,
            'created_at': self.created_at.isoformat()
        }


class StudentProfile(db.Model):
    __tablename__ = 'student_profiles'
    id               = db.Column(db.Integer, primary_key=True)
    user_id          = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    full_name        = db.Column(db.String(100), nullable=False)
    department       = db.Column(db.String(100))
    cgpa             = db.Column(db.Float, default=0.0)
    year_of_study    = db.Column(db.Integer)
    phone            = db.Column(db.String(20))
    resume_filename  = db.Column(db.String(200))
    is_blacklisted   = db.Column(db.Boolean, default=False)
    blacklist_reason = db.Column(db.String(300))

    applications = db.relationship('Application', backref='student',
                                   cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id, 'user_id': self.user_id,
            'full_name': self.full_name, 'department': self.department,
            'cgpa': self.cgpa, 'year_of_study': self.year_of_study,
            'phone': self.phone, 'resume_filename': self.resume_filename,
            'is_blacklisted': self.is_blacklisted,
            'blacklist_reason': self.blacklist_reason,
            'username': self.user.username if self.user else None,
            'email': self.user.email if self.user else None,
            'is_active': self.user.is_active if self.user else True
        }


class CompanyProfile(db.Model):
    __tablename__ = 'company_profiles'
    id               = db.Column(db.Integer, primary_key=True)
    user_id          = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    company_name     = db.Column(db.String(150), nullable=False)
    hr_contact       = db.Column(db.String(100))
    website          = db.Column(db.String(200))
    description      = db.Column(db.Text)
    approval_status  = db.Column(db.String(20), default='pending')
    is_blacklisted   = db.Column(db.Boolean, default=False)
    blacklist_reason = db.Column(db.String(300))

    drives = db.relationship('PlacementDrive', backref='company',
                             cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id, 'user_id': self.user_id,
            'company_name': self.company_name, 'hr_contact': self.hr_contact,
            'website': self.website, 'description': self.description,
            'approval_status': self.approval_status,
            'is_blacklisted': self.is_blacklisted,
            'blacklist_reason': self.blacklist_reason,
            'username': self.user.username if self.user else None,
            'email': self.user.email if self.user else None,
            'is_active': self.user.is_active if self.user else True
        }


class PlacementDrive(db.Model):
    __tablename__ = 'placement_drives'
    id                   = db.Column(db.Integer, primary_key=True)
    company_id           = db.Column(db.Integer, db.ForeignKey('company_profiles.id'), nullable=False)
    drive_name           = db.Column(db.String(150), nullable=False)
    job_title            = db.Column(db.String(100), nullable=False)
    job_description      = db.Column(db.Text)
    eligibility_branch   = db.Column(db.String(200))
    eligibility_cgpa     = db.Column(db.Float, default=0.0)
    eligibility_year     = db.Column(db.Integer)
    salary               = db.Column(db.String(50))
    location             = db.Column(db.String(100))
    application_deadline = db.Column(db.DateTime)
    status               = db.Column(db.String(20), default='pending')
    created_at           = db.Column(db.DateTime, default=datetime.utcnow)

    applications = db.relationship('Application', backref='drive',
                                   cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id, 'company_id': self.company_id,
            'company_name': self.company.company_name if self.company else None,
            'drive_name': self.drive_name, 'job_title': self.job_title,
            'job_description': self.job_description,
            'eligibility_branch': self.eligibility_branch,
            'eligibility_cgpa': self.eligibility_cgpa,
            'eligibility_year': self.eligibility_year,
            'salary': self.salary, 'location': self.location,
            'application_deadline': (self.application_deadline.isoformat()
                                     if self.application_deadline else None),
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'applicant_count': len(self.applications)
        }


class Application(db.Model):
    __tablename__ = 'applications'
    id               = db.Column(db.Integer, primary_key=True)
    student_id       = db.Column(db.Integer, db.ForeignKey('student_profiles.id'), nullable=False)
    drive_id         = db.Column(db.Integer, db.ForeignKey('placement_drives.id'), nullable=False)
    application_date = db.Column(db.DateTime, default=datetime.utcnow)
    status           = db.Column(db.String(20), default='applied')
    interview_type   = db.Column(db.String(50), default='In-person')
    interview_date   = db.Column(db.DateTime)
    remarks          = db.Column(db.String(300))

    __table_args__ = (
        db.UniqueConstraint('student_id', 'drive_id', name='uq_student_drive'),
    )

    def to_dict(self):
        return {
            'id': self.id, 'student_id': self.student_id,
            'student_name': self.student.full_name if self.student else None,
            'student_department': self.student.department if self.student else None,
            'student_cgpa': self.student.cgpa if self.student else None,
            'student_year': self.student.year_of_study if self.student else None,
            'resume_filename': self.student.resume_filename if self.student else None,
            'drive_id': self.drive_id,
            'drive_name': self.drive.drive_name if self.drive else None,
            'job_title': self.drive.job_title if self.drive else None,
            'company_name': (self.drive.company.company_name
                             if self.drive and self.drive.company else None),
            'application_date': self.application_date.isoformat(),
            'status': self.status,
            'interview_type': self.interview_type,
            'interview_date': (self.interview_date.isoformat()
                               if self.interview_date else None),
            'remarks': self.remarks
        }


def create_tables():
    db.create_all()


def seed_admin():
    if not User.query.filter_by(role='admin').first():
        u = User(username='admin', email='admin@institute.edu', role='admin')
        u.set_password('Admin@1234')
        db.session.add(u)
        db.session.commit()
        print('[PPA] Admin seeded → username: admin | password: Admin@1234')
