# Multi-Resume ATS Analyzer & Recruiter Dashboard

Multi-Resume ATS Analyzer is a Streamlit-based web application designed to help recruiters efficiently evaluate and rank multiple resumes against a given job description.

The system analyzes uploaded PDF resumes, calculates ATS-style compatibility scores, identifies missing skills, and predicts interview potential using trained machine learning models. This helps recruiters make faster and more data-driven hiring decisions.

---

## Features

* Upload and analyze multiple PDF resumes
* Extract relevant information from resumes
* Compare resumes with job descriptions
* Generate ATS compatibility scores
* Identify skill gaps in candidate profiles
* Predict interview potential using a trained model
* Recruiter dashboard to rank and evaluate candidates

---

## Tech Stack

### Frontend

* Streamlit

### Backend

* Python

### Machine Learning

* Scikit-learn
* ATS scoring prediction model
* Interview prediction model

### Data Processing

* Pandas
* CSV datasets for training models

### Other Tools

* PDF text extraction
* Pickle (.pkl) for storing trained ML models

---

## Project Modules

### Resume Analyzer

Handles resume uploads and extracts relevant information from PDF resumes.

### ATS Scoring Engine

Compares resume content with job description keywords and generates an ATS-style compatibility score.

### Interview Predictor

Uses a trained machine learning model to estimate a candidate's likelihood of getting shortlisted for an interview.

### Recruiter Dashboard

Displays ranked candidates, ATS scores, and interview predictions in a simple recruiter-friendly interface.

---

## Project Structure

```
multi-resume-ats-analyzer
│
├── app.py
├── resume_analyzer.py
├── ats_engine.py
├── ats_predictor.py
├── interview_predictor.py
├── recruiter_dashboard.py
├── train_model.py
│
├── ats_model.pkl
├── ats_dataset.csv
├── interview_dataset.csv
│
├── requirements.txt
└── README.md
```

---

## Installation

### 1 Clone the Repository

```bash
git clone https://github.com/kavyashreegbhat/multi-resume-ats-analyzer.git
```

### 2 Navigate to Project Folder

```bash
cd multi-resume-ats-analyzer
```

### 3 Install Dependencies

```bash
pip install -r requirements.txt
```

### 4 Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

---

## Example Workflow

1. Recruiter uploads multiple resumes.
2. A job description is provided.
3. The system extracts information from each resume.
4. ATS scores are calculated based on matching skills.
5. Interview prediction model evaluates candidates.
6. Recruiter dashboard ranks candidates accordingly.

---

## Screenshots

(Add screenshots of the application here)

Example:

* Resume upload interface
* ATS score results
* Candidate ranking dashboard

---

## Future Improvements

* Advanced skill extraction system
* Improved ATS scoring algorithms
* Visualization dashboard for recruiter insights
* Support for additional resume formats (DOCX)
* Deployment as an online web application

---

## Author

Kavyashree Bhat
Information Science Student
