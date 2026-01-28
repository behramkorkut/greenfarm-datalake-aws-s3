# Guide d'utilisation - GreenFarm Data Lake

## Prérequis

- Python 3.8+
- AWS CLI configuré
- Compte AWS avec accès S3
- 100 MB d'espace disque

## Installation

### 1. Cloner le projet

```bash
git clone <url-du-repo>
cd greenfarm-datalake
```

2. Créer l'environnement virtuel
```bash
python3 -m venv venv
source venv/bin/activate  # Sur Mac/Linux
# ou
venv\Scripts\activate  # Sur Windows
```

3. Installer les dépendances
```bash 
pip install -r requirements.txt
```

4. Configurer AWS
```bash
aws configure
```

Renseigner :

    AWS Access Key ID
    AWS Secret Access Key
    Default region : eu-west-3
    Default output format : json

5. Modifier la configuration

Éditer config/config.yaml :

    Changer le nom du bucket (doit être unique globalement)
    Ajuster la région si nécessaire

Utilisation
Exécution du pipeline complet
```bash
python src/main.py
```

Vérification du fichier Parquet généré
```bash
python src/verify_parquet.py
```

Consulter les logs
```bash
ls -lh logs/
cat logs/pipeline_<timestamp>.log

#Structure du projet

greenfarm-datalake/
├── config/
│   └── config.yaml          # Configuration centralisée
├── data/
│   ├── raw/                 # Données brutes locales
│   └── processed/           # Données transformées locales
├── logs/                    # Logs d'exécution
├── src/
│   ├── config_loader.py     # Chargement de la config
│   ├── s3_manager.py        # Gestion des opérations S3
│   ├── data_transformer.py  # Transformations des données
│   ├── main.py              # Orchestrateur principal
│   └── verify_parquet.py    # Script de vérification
├── venv/                    # Environnement virtuel Python
├── .gitignore
├── README.md
├── ARCHITECTURE.md
├── USAGE.md
└── requirements.txt
```

Dépannage
Erreur : "Bucket name already exists"

Le nom du bucket doit être unique dans tout AWS. Modifier config/config.yaml avec un nom différent.
Erreur : "Credentials not found"

Exécuter aws configure et renseigner vos clés AWS.
Erreur : "Access Denied"

Vérifier que l'utilisateur IAM a les permissions S3 nécessaires :

    s3:CreateBucket
    s3:PutObject
    s3:GetObject
    s3:DeleteObject
    s3:ListBucket

Le dossier raw/current/ n'apparaît pas dans S3

C'est normal ! S3 n'affiche que les préfixes qui contiennent des objets. Un dossier vide n'est pas visible.
Support

Pour toute question :

    Email : data-team@greenfarm.com
    Slack : #data-engineering
    Documentation AWS S3 : https://docs.aws.amazon.com/s3/

Contributeurs

    Behram K. - Data Engineer
    GreenFarm Data Team EOF




