# Analyse du risque de crédit : probabilité de défaut et perte attendue

**Comment estimer la perte qu'une banque peut attendre sur un portefeuille de crédits ?**

J'ai construit une chaîne d'analyse complète sur un portefeuille de 5 000 crédits simulés : un modèle de probabilité de défaut, une segmentation par niveau de risque et le calcul de la perte attendue.

> ⚠️ **Toutes les données sont synthétiques**, générées par le script Python. Elles ne représentent ni une banque, ni de vrais emprunteurs. Ce modèle ne doit jamais servir à accorder ou refuser un vrai crédit.

## Méthode

1. **Données** : 5 000 dossiers simulés (revenu, montant du prêt, ratio dette / revenu, utilisation du crédit, incidents, ancienneté, objet du prêt). La cible est un défaut sur 12 mois.
2. **Modèle** : régression logistique (scikit-learn), entraînée sur 75 % des dossiers et testée sur les 25 % restants.
3. **Segmentation** : 4 classes de risque selon la probabilité de défaut (PD).
4. **Perte attendue** : EL = PD × LGD × EAD.
5. **Restitution** : requêtes SQL d'agrégation, tableau de bord Excel, rapport et présentation.

## Résultats

| Indicateur | Valeur |
|---|---|
| Taux de défaut observé | 15,2 % |
| PD moyenne estimée | 15,3 % |
| Exposition totale (EAD) | 71,4 M€ |
| Perte attendue | 5,5 M€, soit 7,6 % de l'exposition |
| AUC sur l'échantillon test | 0,67 |

| Classe de risque | Dossiers | PD moyenne | Taux de défaut observé | Perte attendue |
|---|---|---|---|---|
| Faible | 192 | 4,2 % | 5,2 % | 0,03 M€ |
| Modéré | 1 495 | 7,7 % | 8,0 % | 0,63 M€ |
| Élevé | 2 145 | 14,2 % | 13,8 % | 1,95 M€ |
| Très élevé | 1 168 | 28,7 % | 28,6 % | 2,84 M€ |

Les probabilités estimées collent au taux de défaut réellement observé dans chaque classe : le modèle est bien **calibré**.

## Ce que j'ai appris

Ma première version utilisait l'option `class_weight="balanced"`. Elle aide le modèle à repérer les défauts, mais elle **déforme les probabilités** : la PD moyenne montait à 47 % pour un taux de défaut de 17 %, presque tous les dossiers tombaient dans la classe la plus risquée, et la perte attendue était environ 3 fois trop élevée.

Comme la PD entre directement dans le calcul de la perte attendue, elle doit rester calibrée. J'ai donc retiré cette option et vérifié la calibration classe par classe.

## Contenu du dépôt

| Fichier | Description |
|---|---|
| `Credit_Risk_Analytics.py` | Génération des données, modèle, métriques et calcul de la perte attendue |
| `Credit_Risk_Analytics.sql` | Requêtes d'analyse du portefeuille |
| `Credit_Risk_Portfolio_Synthetique.csv` | Portefeuille simulé avec PD, classe de risque et perte attendue |
| `Credit_Risk_Analytics.xlsx` | Tableau de bord, segments, analyse par objet du prêt |
| `Credit_Risk_Rapport.pdf` | Rapport |
| `Credit_Risk_Presentation.pdf` | Présentation (10 slides) |

## Lancer le script

```bash
pip install numpy pandas scikit-learn
python Credit_Risk_Analytics.py
```

## Limites

Approche pédagogique simplifiée : ce n'est pas une mise en œuvre d'IFRS 9 ni des exigences prudentielles. Un modèle réel demanderait des données autorisées, une validation indépendante, des tests de stabilité, de biais et d'équité, et une supervision humaine.

---

Alicia Sellam · Master 1 Programme Grande École, Excelia (Paris)
