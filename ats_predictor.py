import joblib
import re

model = joblib.load("ats_model.pkl")

def predict_ats(resume_text):

    skills = len(re.findall(r"Python|Java|SQL|HTML|ML|AI|Data",resume_text,re.I))

    projects = len(re.findall(r"project",resume_text,re.I))

    certifications = len(re.findall(r"certificate|certification",resume_text,re.I))

    length = len(resume_text)//1000

    score = model.predict([[skills,projects,certifications,length]])

    return int(score[0])