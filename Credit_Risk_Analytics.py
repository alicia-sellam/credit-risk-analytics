"""
PROJET 3 — CREDIT RISK ANALYTICS
Données synthétiques générées pour un exercice pédagogique.
Aucune donnée client réelle. Ne pas utiliser pour des décisions de crédit réelles.
Dépendances : pandas, numpy, scikit-learn
"""
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, precision_score, recall_score, confusion_matrix

rng = np.random.default_rng(42)
n = 5000
income = np.clip(rng.lognormal(np.log(42000), .45, n), 15000, 180000)
loan = np.clip(rng.lognormal(np.log(14000), .55, n), 1000, 60000)
dti = np.clip(rng.beta(2.2, 4.8, n) * .85, .01, .85)
util = np.clip(rng.beta(2, 3, n), 0, 1)
delinq = rng.poisson(.35, n)
tenure = rng.integers(1, 21, n)
employment = np.clip(rng.normal(6, 3, n), 0, 30)
purpose = rng.choice(["Auto", "Personal", "Home improvement", "Education", "Debt consolidation"], n)
logit = -3 + 3.2*dti + 1.65*util + .42*delinq - .035*employment - .025*tenure + .000012*(loan-14000) - .000008*(income-42000)
pd_sim = 1/(1+np.exp(-logit))
default = rng.binomial(1, pd_sim)
ead = loan * (.75 + .25*rng.random(n))
lgd = np.clip(rng.normal(.45, .12, n), .15, .85)
data = pd.DataFrame({
    "annual_income_eur": income, "loan_amount_eur": loan,
    "debt_to_income": dti, "credit_utilization": util,
    "delinquencies_24m": delinq, "employment_years": employment,
    "credit_history_years": tenure, "loan_purpose": purpose,
    "ead_eur": ead, "lgd": lgd, "default_12m": default
})
features = ["annual_income_eur","loan_amount_eur","debt_to_income",
            "credit_utilization","delinquencies_24m","employment_years",
            "credit_history_years"]
X_train, X_test, y_train, y_test = train_test_split(
    data[features], data["default_12m"], test_size=.25,
    random_state=42, stratify=data["default_12m"])
model = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler()),
    ("logit", LogisticRegression(max_iter=1000))
])
model.fit(X_train, y_train)
p = model.predict_proba(X_test)[:, 1]
# Pas de class_weight="balanced" : cette option déforme les probabilités.
# Une PD doit rester calibrée, car elle sert directement au calcul de la perte attendue.
print("Calibration - taux de défaut observé (test):", round(y_test.mean(), 3))
print("Calibration - PD moyenne estimée (test):   ", round(p.mean(), 3))
print("AUC:", round(roc_auc_score(y_test, p), 3))
# Seuil de décision fixé à 20 %, proche du taux de défaut du portefeuille (illustratif).
SEUIL = 0.20
pred = (p >= SEUIL).astype(int)
print(f"Precision (seuil {SEUIL:.0%}):", round(precision_score(y_test, pred, zero_division=0), 3))
print(f"Recall (seuil {SEUIL:.0%}):", round(recall_score(y_test, pred, zero_division=0), 3))
print("Confusion matrix:\n", confusion_matrix(y_test, pred))
data.insert(0, "client_id", [f"C{i:05d}" for i in range(1, n + 1)])
data["pd_model"] = model.predict_proba(data[features])[:, 1]
data["risk_band"] = pd.cut(data["pd_model"], [-.001,.05,.10,.20,1],
                           labels=["Faible","Modéré","Élevé","Très élevé"])
data["expected_loss_eur"] = data["pd_model"] * data["lgd"] * data["ead_eur"]
data.to_csv("credit_risk_portfolio.csv", index=False)
print("Portefeuille exporté : credit_risk_portfolio.csv")
