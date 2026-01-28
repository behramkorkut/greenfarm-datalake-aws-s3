"""
Module de transformation des données IoT.
Applique les transformations nécessaires sur les données brutes.
"""
import pandas as pd
import logging
from datetime import datetime


logger = logging.getLogger(__name__)


class DataTransformer:
    """Classe pour transformer les données IoT."""
    
    def __init__(self):
        """Initialise le transformateur."""
        logger.info("DataTransformer initialisé")
    
    def load_json(self, file_path):
        """
        Charge un fichier JSON dans un DataFrame pandas.
        
        Args:
            file_path (str): Chemin du fichier JSON
            
        Returns:
            pd.DataFrame: DataFrame contenant les données
        """
        try:
            df = pd.read_json(file_path)
            logger.info(f"✅ Fichier JSON chargé: {len(df)} lignes, {len(df.columns)} colonnes")
            logger.info(f"Colonnes: {list(df.columns)}")
            return df
        except Exception as e:
            logger.error(f"❌ Erreur lors du chargement du JSON: {e}")
            raise
    
    def transform(self, df):
        """
        Applique les transformations sur le DataFrame.
        
        Transformations appliquées:
        - Conversion du timestamp en datetime
        - Renommage des colonnes en français
        - Ajout d'une colonne date (YYYY-MM-DD)
        - Ajout d'une colonne heure (HH)
        - Calcul de la moyenne mobile de température sur 3 mesures
        - Suppression des valeurs manquantes
        
        Args:
            df (pd.DataFrame): DataFrame brut
            
        Returns:
            pd.DataFrame: DataFrame transformé
        """
        logger.info("🔄 Début des transformations...")
        
        # 1. Conversion du timestamp
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        logger.info("✅ Timestamp converti en datetime")
        
        # 2. Renommage des colonnes en français (plus clair pour les analystes)
        df = df.rename(columns={
            'device_id': 'identifiant_capteur',
            'timestamp': 'horodatage',
            'temperature': 'temperature_celsius',
            'humidity': 'humidite_pourcent'
        })
        logger.info("✅ Colonnes renommées en français")
        
        # 3. Extraction de la date et de l'heure
        df['date'] = df['horodatage'].dt.date
        df['heure'] = df['horodatage'].dt.hour
        logger.info("✅ Colonnes date et heure ajoutées")
        
        # 4. Tri par capteur et horodatage pour les calculs de moyenne mobile
        df = df.sort_values(['identifiant_capteur', 'horodatage'])
        
        # 5. Calcul de la moyenne mobile de température (rolling window de 3)
        df['temperature_moyenne_mobile_3h'] = df.groupby('identifiant_capteur')['temperature_celsius'].transform(
            lambda x: x.rolling(window=3, min_periods=1).mean()
        )
        logger.info("✅ Moyenne mobile de température calculée")
        
        # 6. Ajout d'une colonne de statut d'humidité (catégorisation)
        def categorize_humidity(humidity):
            if humidity < 40:
                return 'Faible'
            elif humidity <= 60:
                return 'Normal'
            else:
                return 'Élevé'
        
        df['statut_humidite'] = df['humidite_pourcent'].apply(categorize_humidity)
        logger.info("✅ Statut d'humidité catégorisé")
        
        # 7. Suppression des valeurs manquantes (si existantes)
        rows_before = len(df)
        df = df.dropna()
        rows_after = len(df)
        
        if rows_before > rows_after:
            logger.warning(f"⚠️  {rows_before - rows_after} ligne(s) avec valeurs manquantes supprimée(s)")
        else:
            logger.info("✅ Aucune valeur manquante détectée")
        
        # 8. Réorganisation des colonnes pour une meilleure lisibilité
        columns_order = [
            'identifiant_capteur',
            'horodatage',
            'date',
            'heure',
            'temperature_celsius',
            'temperature_moyenne_mobile_3h',
            'humidite_pourcent',
            'statut_humidite'
        ]
        df = df[columns_order]
        
        logger.info(f"✅ Transformations terminées: {len(df)} lignes conservées")
        return df
    
    def save_parquet(self, df, file_path):
        """
        Sauvegarde le DataFrame au format Parquet.
        
        Args:
            df (pd.DataFrame): DataFrame à sauvegarder
            file_path (str): Chemin de destination
            
        Returns:
            bool: True si sauvegarde réussie
        """
        try:
            df.to_parquet(file_path, engine='pyarrow', index=False)
            logger.info(f"✅ Fichier Parquet sauvegardé: {file_path}")
            
            # Afficher un aperçu des statistiques
            logger.info(f"📊 Statistiques du fichier:")
            logger.info(f"   - Nombre de lignes: {len(df)}")
            logger.info(f"   - Nombre de colonnes: {len(df.columns)}")
            logger.info(f"   - Période: {df['date'].min()} à {df['date'].max()}")
            logger.info(f"   - Nombre de capteurs: {df['identifiant_capteur'].nunique()}")
            
            return True
        except Exception as e:
            logger.error(f"❌ Erreur lors de la sauvegarde Parquet: {e}")
            return False
    
    def get_summary_stats(self, df):
        """
        Génère des statistiques résumées sur le DataFrame.
        
        Args:
            df (pd.DataFrame): DataFrame à analyser
            
        Returns:
            dict: Dictionnaire de statistiques
        """
        stats = {
            'total_rows': len(df),
            'total_capteurs': df['identifiant_capteur'].nunique(),
            'temperature_min': df['temperature_celsius'].min(),
            'temperature_max': df['temperature_celsius'].max(),
            'temperature_moyenne': df['temperature_celsius'].mean(),
            'humidite_min': df['humidite_pourcent'].min(),
            'humidite_max': df['humidite_pourcent'].max(),
            'humidite_moyenne': df['humidite_pourcent'].mean(),
            'periode_debut': df['horodatage'].min(),
            'periode_fin': df['horodatage'].max()
        }
        
        return stats