"""
Module de gestion des interactions avec Amazon S3.
Encapsule toutes les opérations S3 (création bucket, upload, download, etc.).
"""
import boto3
import logging
from botocore.exceptions import ClientError
from pathlib import Path


logger = logging.getLogger(__name__)


class S3Manager:
    """Classe pour gérer les opérations S3."""
    
    def __init__(self, region_name):
        """
        Initialise le client S3.
        
        Args:
            region_name (str): Région AWS (ex: eu-west-3)
        """
        self.s3_client = boto3.client('s3', region_name=region_name)
        self.region = region_name
        logger.info(f"Client S3 initialisé pour la région {region_name}")
    
    def create_bucket(self, bucket_name):
        """
        Crée un bucket S3 s'il n'existe pas déjà.
        
        Args:
            bucket_name (str): Nom du bucket à créer
            
        Returns:
            bool: True si créé avec succès, False sinon
        """
        try:
            # Vérifier si le bucket existe déjà
            self.s3_client.head_bucket(Bucket=bucket_name)
            logger.info(f"Le bucket '{bucket_name}' existe déjà")
            return True
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            
            if error_code == '404':
                # Le bucket n'existe pas, on le crée
                try:
                    if self.region == 'us-east-1':
                        # us-east-1 ne nécessite pas de LocationConstraint
                        self.s3_client.create_bucket(Bucket=bucket_name)
                    else:
                        # Les autres régions nécessitent LocationConstraint
                        self.s3_client.create_bucket(
                            Bucket=bucket_name,
                            CreateBucketConfiguration={
                                'LocationConstraint': self.region
                            }
                        )
                    logger.info(f"✅ Bucket '{bucket_name}' créé avec succès")
                    return True
                    
                except ClientError as create_error:
                    logger.error(f"❌ Erreur lors de la création du bucket: {create_error}")
                    return False
            else:
                logger.error(f"❌ Erreur lors de la vérification du bucket: {e}")
                return False
    
    def upload_file(self, local_path, bucket_name, s3_key):
        """
        Upload un fichier local vers S3.
        
        Args:
            local_path (str): Chemin du fichier local
            bucket_name (str): Nom du bucket S3
            s3_key (str): Clé S3 (chemin dans le bucket)
            
        Returns:
            bool: True si upload réussi, False sinon
        """
        try:
            self.s3_client.upload_file(local_path, bucket_name, s3_key)
            logger.info(f"✅ Fichier uploadé: {local_path} → s3://{bucket_name}/{s3_key}")
            return True
        except ClientError as e:
            logger.error(f"❌ Erreur lors de l'upload: {e}")
            return False
    
    def download_file(self, bucket_name, s3_key, local_path):
        """
        Télécharge un fichier depuis S3.
        
        Args:
            bucket_name (str): Nom du bucket S3
            s3_key (str): Clé S3 (chemin dans le bucket)
            local_path (str): Chemin local où sauvegarder le fichier
            
        Returns:
            bool: True si download réussi, False sinon
        """
        try:
            self.s3_client.download_file(bucket_name, s3_key, local_path)
            logger.info(f"✅ Fichier téléchargé: s3://{bucket_name}/{s3_key} → {local_path}")
            return True
        except ClientError as e:
            logger.error(f"❌ Erreur lors du téléchargement: {e}")
            return False
    
    def copy_object(self, bucket_name, source_key, dest_key):
        """
        Copie un objet d'un emplacement S3 à un autre (même bucket).
        
        Args:
            bucket_name (str): Nom du bucket
            source_key (str): Clé source
            dest_key (str): Clé destination
            
        Returns:
            bool: True si copie réussie, False sinon
        """
        try:
            copy_source = {'Bucket': bucket_name, 'Key': source_key}
            self.s3_client.copy_object(
                Bucket=bucket_name,
                CopySource=copy_source,
                Key=dest_key
            )
            logger.info(f"✅ Objet copié: {source_key} → {dest_key}")
            return True
        except ClientError as e:
            logger.error(f"❌ Erreur lors de la copie: {e}")
            return False
    
    def delete_object(self, bucket_name, s3_key):
        """
        Supprime un objet S3.
        
        Args:
            bucket_name (str): Nom du bucket
            s3_key (str): Clé de l'objet à supprimer
            
        Returns:
            bool: True si suppression réussie, False sinon
        """
        try:
            self.s3_client.delete_object(Bucket=bucket_name, Key=s3_key)
            logger.info(f"✅ Objet supprimé: s3://{bucket_name}/{s3_key}")
            return True
        except ClientError as e:
            logger.error(f"❌ Erreur lors de la suppression: {e}")
            return False
    
    def list_objects(self, bucket_name, prefix=''):
        """
        Liste les objets dans un bucket avec un préfixe donné.
        
        Args:
            bucket_name (str): Nom du bucket
            prefix (str): Préfixe pour filtrer les objets
            
        Returns:
            list: Liste des clés des objets trouvés
        """
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=bucket_name,
                Prefix=prefix
            )
            
            if 'Contents' in response:
                objects = [obj['Key'] for obj in response['Contents']]
                logger.info(f"📋 {len(objects)} objet(s) trouvé(s) avec le préfixe '{prefix}'")
                return objects
            else:
                logger.info(f"📋 Aucun objet trouvé avec le préfixe '{prefix}'")
                return []
                
        except ClientError as e:
            logger.error(f"❌ Erreur lors du listing: {e}")
            return []