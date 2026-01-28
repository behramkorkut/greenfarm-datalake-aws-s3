"""Script de nettoyage du bucket AWS S3."""
import boto3
from config_loader import config

s3 = boto3.client('s3', region_name=config.aws_region)
bucket_name = config.bucket_name

print(f"⚠️  Nettoyage du bucket '{bucket_name}'...")

# Lister et supprimer tous les objets
response = s3.list_objects_v2(Bucket=bucket_name)

if 'Contents' in response:
    for obj in response['Contents']:
        print(f"   Suppression : {obj['Key']}")
        s3.delete_object(Bucket=bucket_name, Key=obj['Key'])
    print(f"✅ {len(response['Contents'])} objet(s) supprimé(s)")
else:
    print("ℹ️  Le bucket est déjà vide")

# (Optionnel) Supprimer le bucket lui-même
# s3.delete_bucket(Bucket=bucket_name)
# print(f"✅ Bucket '{bucket_name}' supprimé")