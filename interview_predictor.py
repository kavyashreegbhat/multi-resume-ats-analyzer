import joblib
import re

# Load trained model
model = joblib.load("interview_model.pkl")

def predict_interview(resume_text):

    # Count Skills (simple estimation)
    skills = len(re.findall(r"Python|Java|SQL|HTML|ML|AI|Data", resume_text, re.I))

    # Count Projects
    projects = len(re.findall(r"project", resume_text, re.I))

    # Count Certifications
    certifications = len(re.findall(r"certificate|certification", resume_text, re.I))

    # ATS approximation
    ats_score = skills*5 + projects*10 + certifications*5

    # Prediction
    prediction = model.predict([[skills,projects,certifications,ats_score]])

    if prediction[0] == 1:
        return "High Chance of Interview"
    else:
        return "Low Chance of Interview"