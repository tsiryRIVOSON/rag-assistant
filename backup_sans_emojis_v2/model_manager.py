# src/llm/model_manager.py
import json
import subprocess
from typing import List, Dict, Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class ModelManager:
    """Gestionnaire de modèles LLM"""
    
    def __init__(self):
        self.models_config_file = Path(__file__).parent.parent / "config" / "model_config.yaml"
        self.installed_models = {}
        self._load_installed_models()
    
    def _load_installed_models(self):
        """Charge les modèles installés"""
        try:
            result = subprocess.run(
                ["ollama", "list"],
                capture_output=True,
                text=True
            )
            
            for line in result.stdout.strip().split('\n')[1:]:
                if line:
                    parts = line.split()
                    if parts:
                        model_name = parts[0]
                        self.installed_models[model_name] = {
                            "name": model_name,
                            "installed": True,
                            "size": parts[3] if len(parts) > 3 else "unknown"
                        }
        except Exception as e:
            logger.error(f"Erreur chargement modèles: {e}")
    
    def list_available_models(self) -> List[Dict]:
        """Liste les modèles disponibles"""
        return [
            {
                "name": "llama3",
                "description": "Meta Llama 3 8B",
                "size": "8B",
                "quantization": "q4_K_M",
                "installed": "llama3" in self.installed_models
            },
            {
                "name": "mistral",
                "description": "Mistral 7B",
                "size": "7B",
                "quantization": "q4_K_M",
                "installed": "mistral" in self.installed_models
            },
            {
                "name": "qwen",
                "description": "Qwen 7B",
                "size": "7B",
                "quantization": "q4_K_M",
                "installed": "qwen" in self.installed_models
            },
            {
                "name": "deepseek",
                "description": "DeepSeek 7B",
                "size": "7B",
                "quantization": "q4_K_M",
                "installed": "deepseek" in self.installed_models
            },
            {
                "name": "gemma",
                "description": "Google Gemma 7B",
                "size": "7B",
                "quantization": "q4_K_M",
                "installed": "gemma" in self.installed_models
            },
            {
                "name": "phi3",
                "description": "Microsoft Phi-3 7B",
                "size": "7B",
                "quantization": "q4_K_M",
                "installed": "phi3" in self.installed_models
            }
        ]
    
    def install_model(self, model_name: str) -> bool:
        """Installe un modèle"""
        try:
            logger.info(f"Installation du modèle {model_name}...")
            result = subprocess.run(
                ["ollama", "pull", model_name],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                self._load_installed_models()
                logger.info(f"[OK] Modèle {model_name} installé")
                return True
            else:
                logger.error(f"[ERREUR] Erreur installation {model_name}: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Erreur installation {model_name}: {e}")
            return False
    
    def uninstall_model(self, model_name: str) -> bool:
        """Désinstalle un modèle"""
        try:
            result = subprocess.run(
                ["ollama", "rm", model_name],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                self._load_installed_models()
                logger.info(f"[OK] Modèle {model_name} désinstallé")
                return True
            else:
                logger.error(f"[ERREUR] Erreur désinstallation {model_name}: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Erreur désinstallation {model_name}: {e}")
            return False
    
    def get_model_info(self, model_name: str) -> Optional[Dict]:
        """Récupère les informations d'un modèle"""
        return self.installed_models.get(model_name)
    
    def get_model_config(self, model_name: str) -> Dict:
        """Récupère la configuration d'un modèle"""
        import yaml
        try:
            with open(self.models_config_file, 'r') as f:
                configs = yaml.safe_load(f)
                return configs.get(model_name, {})
        except Exception as e:
            logger.error(f"Erreur lecture config: {e}")
            return {}
    
    def update_model_config(self, model_name: str, config: Dict) -> bool:
        """Met à jour la configuration d'un modèle"""
        try:
            import yaml
            with open(self.models_config_file, 'r') as f:
                configs = yaml.safe_load(f)
            
            configs[model_name] = config
            
            with open(self.models_config_file, 'w') as f:
                yaml.dump(configs, f, default_flow_style=False)
            
            return True
        except Exception as e:
            logger.error(f"Erreur mise à jour config: {e}")
            return False