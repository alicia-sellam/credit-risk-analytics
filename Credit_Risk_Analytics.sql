-- PROJET 3 — CREDIT RISK ANALYTICS
-- Schéma pédagogique; données simulées uniquement.
CREATE TABLE credit_portfolio (
  client_id VARCHAR(12) PRIMARY KEY,
  annual_income_eur DECIMAL(12,2),
  loan_amount_eur DECIMAL(12,2),
  debt_to_income DECIMAL(5,3),
  credit_utilization DECIMAL(5,3),
  delinquencies_24m INTEGER,
  employment_years DECIMAL(5,1),
  credit_history_years INTEGER,
  loan_purpose VARCHAR(40),
  ead_eur DECIMAL(12,2),
  lgd DECIMAL(5,3),
  default_12m INTEGER,
  pd_model DECIMAL(6,5),
  risk_band VARCHAR(20),
  expected_loss_eur DECIMAL(12,2)
);

-- 1) Vue d'ensemble du portefeuille
SELECT COUNT(*) AS nb_dossiers,
       AVG(default_12m * 1.0) AS taux_defaut_observe,
       AVG(pd_model) AS pd_moyenne,
       SUM(ead_eur) AS exposition_totale,
       SUM(expected_loss_eur) AS perte_attendue
FROM credit_portfolio;

-- 2) Profil par classe de risque
SELECT risk_band, COUNT(*) AS nb_dossiers,
       AVG(pd_model) AS pd_moyenne,
       AVG(default_12m * 1.0) AS taux_defaut,
       SUM(ead_eur) AS exposition,
       SUM(expected_loss_eur) AS perte_attendue
FROM credit_portfolio
GROUP BY risk_band
ORDER BY CASE risk_band
  WHEN 'Faible' THEN 1 WHEN 'Modéré' THEN 2
  WHEN 'Élevé' THEN 3 ELSE 4 END;

-- 3) Analyse par finalité du prêt
SELECT loan_purpose, COUNT(*) AS nb_dossiers,
       AVG(pd_model) AS pd_moyenne,
       AVG(default_12m * 1.0) AS taux_defaut,
       SUM(expected_loss_eur) AS perte_attendue
FROM credit_portfolio
GROUP BY loan_purpose
ORDER BY perte_attendue DESC;

-- 4) Principaux dossiers selon la PD (illustration analytique seulement)
SELECT client_id, pd_model, ead_eur, lgd, expected_loss_eur
FROM credit_portfolio
ORDER BY pd_model DESC
LIMIT 20;
