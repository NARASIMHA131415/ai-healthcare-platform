import os
import pickle
import numpy as np
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, Response
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import io
import random

app = Flask(__name__)
app.secret_key = 'healthcare_nexus_pro_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///healthcare.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- Database Models ---

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False) 
    full_name = db.Column(db.String(100))

class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    blood_group = db.Column(db.String(5))
    medical_history = db.Column(db.Text)
    insurance_id = db.Column(db.String(50))

class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    specialization = db.Column(db.String(100))
    experience = db.Column(db.Integer)
    availability = db.Column(db.String(100))
    shift = db.Column(db.String(50))

class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'))
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.id'))
    date = db.Column(db.String(20))
    time = db.Column(db.String(10))
    status = db.Column(db.String(20), default='Pending')

class Bed(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bed_number = db.Column(db.String(10), unique=True)
    type = db.Column(db.String(20))
    status = db.Column(db.String(20), default='Available')
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=True)

class EHR(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'))
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.id'))
    date = db.Column(db.String(20))
    diagnosis = db.Column(db.Text)
    prescription = db.Column(db.Text)
    report_link = db.Column(db.String(200))
    report_status = db.Column(db.String(20), default='Pending')

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    message = db.Column(db.String(255))
    is_read = db.Column(db.Boolean, default=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

# --- AI Models ---
def load_model(filename):
    try:
        with open(f'models/{filename}', 'rb') as f: return pickle.load(f)
    except: return None

disease_model = load_model('disease_model.pkl')
outcome_model = load_model('outcome_model.pkl')

DISEASE_MAP = {
    0: {"name": "Healthy", "severity": "Low", "rec": "Maintain balanced diet and exercise. Routine check-up in 6 months."},
    1: {"name": "Diabetes", "severity": "Medium", "rec": "Low-glycemic diet, blood sugar monitoring, and endocrinology follow-up."},
    2: {"name": "Heart Disease", "severity": "High", "rec": "Immediate cardiology consult, low-sodium diet, and BP management."},
    3: {"name": "Kidney Disease", "severity": "High", "rec": "Nephrologist consultation, renal function tests, and fluid regulation."}
}

def export_to_csv(data):
    if not data: return None
    df = pd.DataFrame(data)
    output = io.StringIO()
    df.to_csv(output, index=False)
    return output.getvalue()

# --- Routes ---

@app.route('/')
def index():
    if 'user_id' in session:
        role = session.get('role')
        if role == 'admin': return redirect(url_for('admin_dashboard'))
        if role == 'doctor': return redirect(url_for('doctor_dashboard'))
        if role == 'patient': return redirect(url_for('patient_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username, password = request.form.get('username'), request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            session.update({'user_id': user.id, 'username': user.username, 'role': user.role})
            return redirect(url_for('index'))
        flash('Invalid credentials', 'danger')
    return render_template('auth/login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# --- Admin Module ---

@app.route('/admin/dashboard')
def admin_dashboard():
    if session.get('role') != 'admin': return redirect(url_for('login'))
    return render_template('admin/dashboard.html', 
                           total_patients=Patient.query.count(), 
                           total_doctors=Doctor.query.count(), 
                           available_beds=Bed.query.filter_by(status='Available').count(),
                           total_beds=Bed.query.count())

@app.route('/admin/beds')
def manage_beds():
    if session.get('role') != 'admin': return redirect(url_for('login'))
    bed_type = request.args.get('type')
    status = request.args.get('status')
    query = Bed.query
    if bed_type: query = query.filter_by(type=bed_type)
    if status: query = query.filter_by(status=status)
    return render_template('admin/beds.html', beds=query.all())

@app.route('/admin/beds/update/<int:id>', methods=['POST'])
def update_bed(id):
    bed = Bed.query.get(id)
    bed.status = request.form.get('status')
    db.session.commit()
    return redirect(url_for('manage_beds'))

@app.route('/admin/staff', methods=['GET', 'POST'])
def manage_staff():
    if session.get('role') != 'admin': return redirect(url_for('login'))
    search = request.args.get('search')
    if request.method == 'POST':
        u = User(username=request.form.get('username'), password=generate_password_hash('doc123'), role='doctor', full_name=request.form.get('name'))
        db.session.add(u); db.session.commit()
        d = Doctor(user_id=u.id, specialization=request.form.get('spec'), experience=5, availability='9-5', shift=request.form.get('shift'))
        db.session.add(d); db.session.commit()
    query = Doctor.query
    if search:
        query = query.join(User).filter((User.full_name.contains(search)) | (Doctor.specialization.contains(search)))
    doctors = query.all()
    users = {u.id: u.full_name for u in User.query.filter_by(role='doctor').all()}
    return render_template('admin/doctors.html', doctors=doctors, doc_map=users)

# --- Doctor Module ---

@app.route('/doctor/dashboard')
def doctor_dashboard():
    if session.get('role') != 'doctor': return redirect(url_for('login'))
    status_filter = request.args.get('status')
    doc = Doctor.query.filter_by(user_id=session['user_id']).first()
    query = Appointment.query.filter_by(doctor_id=doc.id)
    if status_filter: query = query.filter_by(status=status_filter)
    return render_template('doctor/dashboard.html', doctor=doc, appointments=query.all())

@app.route('/doctor/predict', methods=['GET', 'POST'])
def predict():
    if session.get('role') != 'doctor': return redirect(url_for('login'))
    res = None
    if request.method == 'POST':
        feats = [int(request.form.get('age')), int(request.form.get('bp')), int(request.form.get('sugar')), int(request.form.get('chol')), float(request.form.get('bmi'))]
        pred_idx = disease_model.predict([feats])[0]
        stay = outcome_model.predict([feats])[0]
        res = DISEASE_MAP[pred_idx].copy()
        res['stay_days'] = int(stay)
        res['risk_score'] = 100 if pred_idx > 0 else 10
    return render_template('doctor/predict.html', result=res)

@app.route('/doctor/ehr', methods=['GET', 'POST'])
def manage_ehr():
    if session.get('role') != 'doctor': return redirect(url_for('login'))
    if request.method == 'POST':
        doc = Doctor.query.filter_by(user_id=session['user_id']).first()
        rec = EHR(patient_id=request.form.get('p_id'), doctor_id=doc.id, date=datetime.now().strftime('%Y-%m-%d'), diagnosis=request.form.get('diag'), prescription=request.form.get('pres'))
        db.session.add(rec); db.session.commit()
    return render_template('doctor/ehr.html', patients=Patient.query.all(), records=EHR.query.all())

# --- Patient Module ---

@app.route('/patient/dashboard')
def patient_dashboard():
    if session.get('role') != 'patient': return redirect(url_for('login'))
    pat = Patient.query.filter_by(user_id=session['user_id']).first()
    appts = Appointment.query.filter_by(patient_id=pat.id).all()
    spec_filter = request.args.get('spec')
    query = Doctor.query
    if spec_filter: query = query.filter_by(specialization=spec_filter)
    docs = [{'id': d.id, 'name': User.query.get(d.user_id).full_name, 'spec': d.specialization} for d in query.all()]
    return render_template('patient/dashboard.html', patient=pat, appointments=appts, doctors=docs)

@app.route('/patient/book', methods=['POST'])
def book():
    pat = Patient.query.filter_by(user_id=session['user_id']).first()
    appt = Appointment(patient_id=pat.id, doctor_id=request.form.get('doc_id'), date=request.form.get('date'), time=request.form.get('time'))
    db.session.add(appt); db.session.commit()
    flash('Booking Requested!', 'success')
    return redirect(url_for('patient_dashboard'))

@app.route('/patient/records')
def records():
    pat = Patient.query.filter_by(user_id=session['user_id']).first()
    recs = EHR.query.filter_by(patient_id=pat.id).all()
    return render_template('patient/records.html', records=recs)

@app.route('/patient/download_records')
def download_records():
    if session.get('role') != 'patient': return redirect(url_for('login'))
    pat = Patient.query.filter_by(user_id=session['user_id']).first()
    recs = EHR.query.filter_by(patient_id=pat.id).all()
    data = [{"Date": r.date, "Diagnosis": r.diagnosis, "Prescription": r.prescription} for r in recs]
    csv_data = export_to_csv(data)
    return Response(csv_data, mimetype="text/csv", headers={"Content-disposition": "attachment; filename=my_health_summary.csv"})

@app.route('/patient/upload', methods=['POST'])
def upload():
    pat = Patient.query.filter_by(user_id=session['user_id']).first()
    rec = EHR(patient_id=pat.id, date=datetime.now().strftime('%Y-%m-%d'), diagnosis="Report Uploaded", prescription="Awaiting Review", report_link=request.form.get('name'), report_status='Pending')
    db.session.add(rec); db.session.commit()
    flash('Uploaded!', 'success')
    return redirect(url_for('records'))

@app.route('/notifications')
def notifications():
    notifs = Notification.query.filter_by(user_id=session['user_id']).all()
    for n in notifs: n.is_read = True
    db.session.commit()
    return render_template('notifications.html', notifs=notifs)

# --- Init ---
def init_db():
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', password=generate_password_hash('admin123'), role='admin', full_name='Super Admin')
            db.session.add(admin)
            doc_u = User(username='doctor1', password=generate_password_hash('doc123'), role='doctor', full_name='Dr. Smith')
            db.session.add(doc_u); db.session.commit()
            doc = Doctor(user_id=doc_u.id, specialization='Cardiology', experience=10, availability='9-5', shift='Day')
            db.session.add(doc)
            pat_u = User(username='patient1', password=generate_password_hash('pat123'), role='patient', full_name='John Doe')
            db.session.add(pat_u); db.session.commit()
            pat = Patient(user_id=pat_u.id, age=40, gender='Male', blood_group='O+', medical_history='None')
            db.session.add(pat)
            for i in range(1, 11):
                db.session.add(Bed(bed_number=f'B{i}', type='General' if i>5 else 'ICU', status='Available'))
            db.session.commit()

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
