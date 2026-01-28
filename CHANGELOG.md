
# Changelog

## [1.0.0] - 2026-01-27

### Ajouté
- ✅ Pipeline ETL complet raw → processed + archived
- ✅ Création automatique du bucket S3
- ✅ Upload/download de fichiers vers S3
- ✅ Transformations des données IoT :
  - Conversion des timestamps
  - Renommage des colonnes en français
  - Calcul de moyenne mobile de température
  - Catégorisation de l'humidité
- ✅ Export au format Parquet optimisé
- ✅ Archivage automatique avec horodatage
- ✅ Système de logging complet
- ✅ Configuration externalisée (YAML)
- ✅ Architecture modulaire (séparation des responsabilités)
- ✅ Documentation complète (README, ARCHITECTURE, USAGE)

### Testé
- ✅ 600 lignes de données IoT (5 capteurs)
- ✅ Région eu-west-3 (Paris)
- ✅ Python 3.9 sur macOS M1

### Performance
- Temps d'exécution : ~2 secondes
- Taille fichier JSON : 74 KB
- Taille fichier Parquet : ~22 KB (compression 70%)

## Prochaines versions (Roadmap)

### [1.1.0] - À venir
- [ ] Tests unitaires (pytest)
- [ ] CI/CD avec GitHub Actions
- [ ] Docker containerization

### [1.2.0] - À venir
- [ ] Intégration avec AWS Lambda
- [ ] Déclenchement automatique (EventBridge)
- [ ] Notifications SNS en cas d'erreur

### [2.0.0] - À venir
- [ ] Support multi-formats (CSV, Avro, ORC)
- [ ] Partitionnement par date
- [ ] Catalogue de données (AWS Glue)
- [ ] Requêtes SQL (AWS Athena)


