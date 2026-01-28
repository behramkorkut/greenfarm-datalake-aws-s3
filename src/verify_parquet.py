"""Script de vérification du fichier Parquet généré."""
import pandas as pd
from pathlib import Path

# Chemin du fichier
parquet_file = Path(__file__).parent.parent / 'data' / 'processed' / 'capteurs_iot.parquet'

# Lecture
df = pd.read_parquet(parquet_file)

print("=" * 80)
print("📊 VÉRIFICATION DU FICHIER PARQUET")
print("=" * 80)
print(f"\n✅ Fichier chargé avec succès: {parquet_file}")
print(f"\n📋 Shape: {df.shape[0]} lignes x {df.shape[1]} colonnes")
print(f"\n📋 Colonnes:\n{list(df.columns)}")
print(f"\n📊 Aperçu des 10 premières lignes:\n")
print(df.head(10))
print(f"\n📈 Statistiques descriptives:\n")
print(df.describe())
print(f"\n🔍 Répartition du statut d'humidité:\n")
print(df['statut_humidite'].value_counts())