import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib

# Load dataset
data = pd.read_csv("interview_dataset.csv")

# Features and Target
X = data[["skills","projects","certifications","ats_score"]]
y = data["selected"]

# Train Model
model = RandomForestClassifier()
model.fit(X,y)

# Save Model
joblib.dump(model,"interview_model.pkl")

print("Model Trained Successfully")