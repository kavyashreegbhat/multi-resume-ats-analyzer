import pandas as pd
from sklearn.ensemble import RandomForestRegressor
import joblib

data = pd.read_csv("ats_dataset.csv")

X = data[["skills","projects","certifications","length"]]
y = data["score"]

model = RandomForestRegressor()

model.fit(X,y)

joblib.dump(model,"ats_model.pkl")

print("ATS Model Trained")