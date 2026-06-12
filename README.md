🏥 AI-Powered Healthcare Prediction & Resource Management System
HealthAI Nexus is a comprehensive intelligent healthcare platform that combines Machine Learning with hospital operational management. It helps hospitals predict patient outcomes, manage critical resources (beds/staff), and streamline the patient-doctor workflow.

🌟 Key Features
1. AI-Powered Diagnostics
Disease Prediction: Predicts potential diseases (Diabetes, Heart Disease, Kidney Disease) using vitals.
Outcome Prediction: Predicts the estimated hospital stay duration for resource planning.
Smart Recommendations: Provides automated treatment paths based on AI diagnosis.
2. Hospital Operations
Bed Management: Real-time tracking of ICU and General beds with filtering and status updates.
Staff Management: Administrative control over doctor registration, specializations, and shifts.
Appointment System: Full booking workflow with status tracking (Pending 
→
→ Approved 
→
→ Completed).
3. Clinical Workflow & EHR
Electronic Health Records (EHR): Centralized digital records for every patient.
Report Analysis: Support for lab report uploads and doctor review.
Data Export: One-click CSV exports for medical records, bed lists, and appointment logs.
4. Patient Engagement
AI Chatbot: Integrated assistant for navigation and symptom guidance.
Notification Center: Real-time alerts for report availability and appointment updates.
💻 Local Setup (VS Code)
Follow these steps to run the project on your local machine:

Prerequisites
Python 3.8+ installed.
VS Code installed.
Git (optional, if cloning from GitHub).
Installation Steps
Open the Project:
Open the project folder in VS Code.

Create a Virtual Environment (Recommended):
Open the VS Code terminal (
Ctrl
+
‘
Ctrl+‘) and run:

Bash

python -m venv venv
Windows: venv\\Scripts\\activate
Mac/Linux: source venv/bin/activate
Install Dependencies:

Bash

pip install -r requirements.txt
Run the Application:

Bash

python app.py
The server will start at http://127.0.0.1:5000. Open this link in your browser.

Default Credentials
Role	Username	Password
Admin	admin	admin123
Doctor	doctor1	doc123
Patient	patient1	pat123
🚀 Render Deployment Guide
Since this project is a Monolithic Flask App, you only need to create one Web Service on Render.

Step-by-Step Deployment
Push to GitHub: Ensure your code is pushed to a GitHub repository.
Create Web Service:
Log in to Render.com.
Click New + 
→
→ Web Service.
Connect your GitHub repository.
Configure Service Settings:
Name: healthai-nexus (or any name).
Runtime: Python 3.
Build Command:
Bash

pip install -r requirements.txt
Start Command:
Bash

gunicorn app:app
Advanced Settings:
Environment Variables: Add PYTHON_VERSION = 3.10.0 to ensure compatibility.
Deploy: Click Create Web Service. Render will build the app and provide you with a public URL.
📂 Project Architecture
text

HealthAI-Nexus/
├── app.py              # Main Backend & Routing
├── requirements.txt    # Python dependencies
├── train_models.py     # AI Training script
├── models/             # Trained .pkl AI models
├── static/             # CSS and JS assets
│   ├── css/style.css
│   └── js/main.js
└── templates/          # HTML Pages
    ├── admin/          # Bed & Staff Management
    ├── doctor/         # EHR & AI Predictor
    ├── patient/        # Dashboard & Records
    └── auth/           # Login/Registration
🛠️ Tech Stack
Backend: Flask, SQLAlchemy, Pandas, NumPy.
Frontend: HTML5, Tailwind CSS, JavaScript.
AI/ML: Scikit-learn (Random Forest Classifier & Regressor).
Server: Gunicorn (for production).