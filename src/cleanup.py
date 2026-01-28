"""
Script de nettoyage du bucket S3.
À utiliser avec précaution : supprime TOUS les objets du bucket.
"""
import boto3
import logging
from config_loader import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def cleanup_bucket():
    """Supprime tous les objets du bucket (mais pas le bucket lui-même)."""
    
    s3 = boto3.client('s3', region_name=config.aws_region)
    bucket_name = config.bucket_name
    
    logger.warning(f"⚠️  ATTENTION : Vous allez supprimer TOUS les objets du bucket '{bucket_name}'")
    confirmation = input("Tapez 'DELETE' pour confirmer : ")
    
    if confirmation != "DELETE":
        logger.info("❌ Annulation du nettoyage")
        return
    
    logger.info("🗑️  Suppression en cours...")
    
    # Lister et supprimer tous les objets
    response = s3.list_objects_v2(Bucket=bucket_name)
    
    if 'Contents' in response:
        for obj in response['Contents']:
            logger.info(f"   Suppression de : {obj['Key']}")
            s3.delete_object(Bucket=bucket_name, Key=obj['Key'])
        
        logger.info(f"✅ {len(response['Contents'])} objet(s) supprimé(s)")
    else:
        logger.info("ℹ️  Le bucket est déjà vide")
    
    logger.info("✅ Nettoyage terminé")


if __name__ == "__main__":
    cleanup_bucket()