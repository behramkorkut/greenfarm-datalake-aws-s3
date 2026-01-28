# Architecture du Data Lake GreenFarm

## Vue d'ensemble

Ce projet implémente un Data Lake sur AWS S3 pour le traitement des données IoT de GreenFarm.

## Flux de données
```
┌─────────────────┐
│ Capteurs IoT    │
│ (5 capteurs)    │
└────────┬────────┘
         │
         │ Export JSON quotidien
         ▼
┌─────────────────────────────────────────────────────────┐
│ AWS S3 BUCKET                                           │
│ greenfarm-datalake-demo-berham2026 (eu-west-3)         │
│                                                         │
│ ┌──────────────────────────────────────────────────┐   │
│ │ raw/current/                                     │   │
│ │ • Zone tampon pour fichiers en attente           │   │
│ │ • Vidée après traitement                         │   │
│ └──────────────────┬───────────────────────────────┘   │
│                    │                                    │
│                    │ Pipeline ETL Python                │
│                    │                                    │
│ ┌──────────────────▼───────────────────────────────┐   │
│ │ processed/                                       │   │
│ │ • Données transformées au format Parquet         │   │
│ │ • Prêtes pour l'analyse                          │   │
│ └──────────────────────────────────────────────────┘   │
│                                                         │
│ ┌──────────────────────────────────────────────────┐   │
│ │ raw/archived/                                    │   │
│ │ • Historique complet des fichiers bruts          │   │
│ │ • Horodatage pour traçabilité                    │   │
│ └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘

```


## Transformations appliquées

### 1. Nettoyage et normalisation
- Conversion des timestamps en datetime
- Renommage des colonnes en français
- Suppression des valeurs manquantes

### 2. Enrichissement
- **date** : Extraction de la date (YYYY-MM-DD)
- **heure** : Extraction de l'heure (0-23)
- **temperature_moyenne_mobile_3h** : Moyenne mobile sur 3 mesures (lissage des variations)
- **statut_humidite** : Catégorisation (Faible < 40%, Normal 40-60%, Élevé > 60%)

### 3. Optimisation
- Format de sortie : **Parquet** (compression + indexation colonnaire)
- Gain d'espace : ~70% vs JSON
- Performance de lecture : ~10x plus rapide pour les analyses

## Statistiques des données traitées

| Métrique | Valeur |
|----------|--------|
| Nombre de lignes | 600 |
| Nombre de capteurs | 5 |
| Période couverte | 1 jour (08h00 - 17h55) |
| Fréquence de mesure | 5 minutes |
| Température min/max | 13.52°C / 26.16°C |
| Température moyenne | 20.1°C |
| Humidité min/max | 35% / 69% |
| Humidité moyenne | 49.6% |

## Technologies utilisées

- **AWS S3** : Stockage objet scalable
- **Python 3.9** : Langage de programmation
- **Boto3** : SDK AWS pour Python
- **Pandas** : Manipulation de données
- **PyArrow** : Lecture/écriture Parquet

## Sécurité

- ✅ Authentification via AWS CLI (credentials file)
- ✅ Principe du moindre privilège (utilisateur Data-Behram)
- ✅ Configuration externalisée (pas de secrets en dur)
- ✅ Bucket privé par défaut
- ✅ Région EU (eu-west-3) pour conformité RGPD

## Performance

- Temps d'exécution : ~2 secondes pour 600 lignes
- Scalabilité : Architecture prête pour des millions de lignes
- Coût AWS : ~0.023 USD/GB/mois (classe STANDARD)

## Maintenance

### Exécution manuelle
```bash
source venv/bin/activate
python src/main.py
```

Exécution automatisée (future amélioration)

    AWS Lambda (déclenchement automatique)
    AWS EventBridge (scheduling)
    Apache Airflow (orchestration complexe)

Monitoring

    Logs horodatés dans logs/
    Niveau : INFO
    Rétention : À définir selon politique entreprise

Évolutions futures

    Automatisation de l'ingestion
        Intégration avec Airbyte/Fivetran
        Déclenchement automatique du pipeline

    Data Quality
        Validation des schémas (Great Expectations)
        Alertes en cas d'anomalies

    Governance
        Catalogue de données (AWS Glue Catalog)
        Lignage des données (Apache Atlas)

    Analytics
        Requêtes SQL avec AWS Athena
        Dashboards avec QuickSight/Grafana

    Cost Optimization
        Lifecycle policies (transition vers S3 Glacier après 90 jours)
        Compression avancée EOF




## Résumé final : Ce que tu as créé

Nous avons développé un Data Lake professionnel avec :
✅ Architecture

    Structure claire et évolutive
    Séparation des zones (raw/current, raw/archived, processed)
    Pattern ETL standard en entreprise

✅ Code de qualité

    Modulaire et maintenable
    Logging complet
    Gestion des erreurs
    Configuration externalisée

✅ Documentation

    README pour la présentation
    ARCHITECTURE pour la technique
    USAGE pour les utilisateurs
    CHANGELOG pour le suivi des versions

✅ Sécurité

    Pas de credentials en dur
    Configuration AWS CLI
    .gitignore complet

✅ Performance

    Format Parquet optimisé
    Compression 70%
    Lecture 10x plus rapide
