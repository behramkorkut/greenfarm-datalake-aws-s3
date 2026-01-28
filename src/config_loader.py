"""
Module de chargement de la configuration du projet.
Lit le fichier config.yaml et expose les paramètres.
"""
import yaml
import os
from pathlib import Path


class Config:
    """Classe pour gérer la configuration du projet."""
    
    def __init__(self, config_path='config/config.yaml'):
        """
        Initialise la configuration en chargeant le fichier YAML.
        
        Args:
            config_path (str): Chemin vers le fichier de configuration
        """
        # Obtenir le chemin absolu du projet (parent du dossier src)
        project_root = Path(__file__).parent.parent
        full_config_path = project_root / config_path
        
        with open(full_config_path, 'r') as f:
            self._config = yaml.safe_load(f)
    
    @property
    def aws_region(self):
        """Retourne la région AWS."""
        return self._config['aws']['region']
    
    @property
    def bucket_name(self):
        """Retourne le nom du bucket S3."""
        return self._config['aws']['bucket_name']
    
    @property
    def raw_current_prefix(self):
        """Retourne le préfixe S3 pour raw/current/."""
        return self._config['s3_structure']['raw_current']
    
    @property
    def raw_archived_prefix(self):
        """Retourne le préfixe S3 pour raw/archived/."""
        return self._config['s3_structure']['raw_archived']
    
    @property
    def processed_prefix(self):
        """Retourne le préfixe S3 pour processed/."""
        return self._config['s3_structure']['processed']
    
    @property
    def input_file(self):
        """Retourne le nom du fichier d'entrée."""
        return self._config['data']['input_file']
    
    @property
    def output_file(self):
        """Retourne le nom du fichier de sortie."""
        return self._config['data']['output_file']
    
    @property
    def log_level(self):
        """Retourne le niveau de logging."""
        return self._config['logging']['level']
    
    @property
    def log_format(self):
        """Retourne le format de logging."""
        return self._config['logging']['format']


# Instance globale de configuration (singleton pattern)
config = Config()