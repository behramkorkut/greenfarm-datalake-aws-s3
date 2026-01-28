"""
Script principal du pipeline ETL GreenFarm.
Orchestration du flux: raw/current → transformation → processed + archived
"""
import logging
import sys
from pathlib import Path
from datetime import datetime

# Import des modules du projet
from config_loader import config
from s3_manager import S3Manager
from data_transformer import DataTransformer


def setup_logging():
    """Configure le système de logging."""
    # Créer le dossier logs s'il n'existe pas
    log_dir = Path(__file__).parent.parent / 'logs'
    log_dir.mkdir(exist_ok=True)
    
    # Nom du fichier de log avec timestamp
    log_file = log_dir / f"pipeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    
    # Configuration du logging
    logging.basicConfig(
        level=getattr(logging, config.log_level),
        format=config.log_format,
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    return logging.getLogger(__name__)


def main():
    """Fonction principale du pipeline ETL."""
    
    # Configuration du logging
    logger = setup_logging()
    logger.info("=" * 80)
    logger.info("🚀 DÉMARRAGE DU PIPELINE GREENFARM DATA LAKE")
    logger.info("=" * 80)
    
    try:
        # 1. INITIALISATION
        logger.info("\n📦 ÉTAPE 1: Initialisation des composants")
        s3_manager = S3Manager(region_name=config.aws_region)
        transformer = DataTransformer()
        
        # Chemins locaux
        project_root = Path(__file__).parent.parent
        local_raw_file = project_root / 'data' / 'raw' / config.input_file
        local_processed_file = project_root / 'data' / 'processed' / config.output_file
        
        logger.info(f"📂 Fichier source: {local_raw_file}")
        logger.info(f"📂 Fichier destination: {local_processed_file}")
        
        # 2. CRÉATION DU BUCKET S3
        logger.info(f"\n🪣 ÉTAPE 2: Création/Vérification du bucket S3")
        if not s3_manager.create_bucket(config.bucket_name):
            logger.error("❌ Impossible de créer ou d'accéder au bucket")
            return False
        
        # 3. UPLOAD DU FICHIER BRUT VERS S3 (raw/current/)
        logger.info(f"\n⬆️  ÉTAPE 3: Upload du fichier brut vers S3")
        raw_current_key = config.raw_current_prefix + config.input_file
        
        if not s3_manager.upload_file(
            local_path=str(local_raw_file),
            bucket_name=config.bucket_name,
            s3_key=raw_current_key
        ):
            logger.error("❌ Échec de l'upload du fichier brut")
            return False
        
        # 4. TRANSFORMATION DES DONNÉES
        logger.info(f"\n🔄 ÉTAPE 4: Transformation des données")
        
        # Charger le JSON
        df = transformer.load_json(str(local_raw_file))
        
        # Afficher un aperçu des données brutes
        logger.info(f"\n📊 Aperçu des données brutes (5 premières lignes):")
        logger.info(f"\n{df.head()}")
        
        # Appliquer les transformations
        df_transformed = transformer.transform(df)
        
        # Afficher un aperçu des données transformées
        logger.info(f"\n📊 Aperçu des données transformées (5 premières lignes):")
        logger.info(f"\n{df_transformed.head()}")
        
        # Afficher les statistiques
        stats = transformer.get_summary_stats(df_transformed)
        logger.info(f"\n📈 Statistiques des données:")
        for key, value in stats.items():
            logger.info(f"   - {key}: {value}")
        
        # Sauvegarder en Parquet localement
        if not transformer.save_parquet(df_transformed, str(local_processed_file)):
            logger.error("❌ Échec de la sauvegarde Parquet")
            return False
        
        # 5. UPLOAD DU FICHIER TRANSFORMÉ VERS S3 (processed/)
        logger.info(f"\n⬆️  ÉTAPE 5: Upload du fichier transformé vers S3")
        processed_key = config.processed_prefix + config.output_file
        
        if not s3_manager.upload_file(
            local_path=str(local_processed_file),
            bucket_name=config.bucket_name,
            s3_key=processed_key
        ):
            logger.error("❌ Échec de l'upload du fichier transformé")
            return False
        
        # 6. ARCHIVAGE DU FICHIER BRUT
        logger.info(f"\n📦 ÉTAPE 6: Archivage du fichier brut")
        
        # Générer un nom avec timestamp pour l'archive
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        archived_key = config.raw_archived_prefix + f"{config.input_file.replace('.json', '')}_{timestamp}.json"
        
        # Copier vers archived/
        if not s3_manager.copy_object(
            bucket_name=config.bucket_name,
            source_key=raw_current_key,
            dest_key=archived_key
        ):
            logger.error("❌ Échec de l'archivage")
            return False
        
        # Supprimer de current/
        if not s3_manager.delete_object(
            bucket_name=config.bucket_name,
            s3_key=raw_current_key
        ):
            logger.error("❌ Échec de la suppression du fichier dans current/")
            return False
        
        # 7. VÉRIFICATION FINALE
        logger.info(f"\n✅ ÉTAPE 7: Vérification de la structure S3")
        
        logger.info("\n📋 Contenu de raw/current/ (devrait être vide):")
        objects = s3_manager.list_objects(config.bucket_name, config.raw_current_prefix)
        for obj in objects:
            logger.info(f"   - {obj}")
        
        logger.info("\n📋 Contenu de raw/archived/:")
        objects = s3_manager.list_objects(config.bucket_name, config.raw_archived_prefix)
        for obj in objects:
            logger.info(f"   - {obj}")
        
        logger.info("\n📋 Contenu de processed/:")
        objects = s3_manager.list_objects(config.bucket_name, config.processed_prefix)
        for obj in objects:
            logger.info(f"   - {obj}")
        
        # 8. SUCCÈS
        logger.info("\n" + "=" * 80)
        logger.info("✅ PIPELINE TERMINÉ AVEC SUCCÈS !")
        logger.info("=" * 80)
        logger.info(f"\n📊 Résumé:")
        logger.info(f"   - Bucket S3: {config.bucket_name}")
        logger.info(f"   - Région: {config.aws_region}")
        logger.info(f"   - Lignes traitées: {len(df_transformed)}")
        logger.info(f"   - Fichier processed: s3://{config.bucket_name}/{processed_key}")
        logger.info(f"   - Fichier archived: s3://{config.bucket_name}/{archived_key}")
        
        return True
        
    except Exception as e:
        logger.error(f"\n❌ ERREUR CRITIQUE: {e}", exc_info=True)
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)