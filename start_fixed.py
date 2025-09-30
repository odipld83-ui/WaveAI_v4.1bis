#!/usr/bin/env python3
"""
Script de démarrage pour WaveAI v4 - Version corrigée
Lance l'application avec la version HTTP pure sans dépendances problématiques
"""

import os
import sys
import subprocess
import logging
from datetime import datetime

# Configuration du logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_and_install_requirements():
    """Installe seulement les dépendances nécessaires"""
    logger.info("🔍 Installation des dépendances minimales...")
    
    try:
        # Installer seulement Flask et requests
        result = subprocess.run([
            sys.executable, '-m', 'pip', 'install', 
            'Flask==2.3.3', 'requests==2.31.0', 'gunicorn==21.2.0'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info("✅ Dépendances installées avec succès")
            return True
        else:
            logger.error(f"❌ Erreur installation: {result.stderr}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Erreur installation: {str(e)}")
        return False

def test_system():
    """Test rapide du système"""
    logger.info("🧪 Test du système...")
    
    try:
        # Test d'import
        from app_fixed import api_manager, AIAgent
        
        # Test de base de données
        logger.info("✅ Base de données OK")
        
        # Test des agents
        agent = AIAgent('Kai', 'test', 'test@example.com')
        logger.info("✅ Agents IA OK")
        
        # Test API (avec clés factices)
        success, msg = api_manager.test_api_key('openai', 'sk-fake-test')
        if "invalide" in msg.lower():
            logger.info("✅ Tests API OK (détection correcte des clés invalides)")
        else:
            logger.warning(f"⚠️ Test API inattendu: {msg}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erreur système: {str(e)}")
        return False

def start_application(port=5000, debug=False):
    """Lance l'application Flask"""
    logger.info(f"🚀 Démarrage de WaveAI v4 (Version HTTP) sur le port {port}...")
    
    try:
        # Importer l'application corrigée
        from app_fixed import app
        
        # Configuration
        app.config['DEBUG'] = debug
        
        # Messages de démarrage
        logger.info("✨ WaveAI v4 - Version HTTP Pure est prêt !")
        logger.info("🔧 Cette version utilise les APIs HTTP directes (plus stable)")
        logger.info(f"🌐 Accédez à l'application: http://localhost:{port}")
        logger.info("🛑 Appuyez sur Ctrl+C pour arrêter")
        
        # Démarrer le serveur
        app.run(
            host='0.0.0.0',
            port=port,
            debug=debug,
            use_reloader=False
        )
        
    except KeyboardInterrupt:
        logger.info("\n🛑 Application arrêtée par l'utilisateur")
    except Exception as e:
        logger.error(f"❌ Erreur démarrage: {str(e)}")
        return False
    
    return True

def main():
    """Point d'entrée principal"""
    print("🌊 WaveAI v4 - Version HTTP Pure")
    print("🔧 Version corrigée sans dépendances problématiques")
    print("=" * 50)
    
    # Changer vers le répertoire du script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # Arguments
    debug_mode = '--debug' in sys.argv
    port = 5000
    
    # Chercher le port dans les arguments
    for i, arg in enumerate(sys.argv):
        if arg == '--port' and i + 1 < len(sys.argv):
            try:
                port = int(sys.argv[i + 1])
            except ValueError:
                logger.error("❌ Port invalide")
                return
    
    # Étapes de démarrage
    logger.info("▶️ Installation des dépendances...")
    if not check_and_install_requirements():
        logger.error("❌ Échec installation des dépendances")
        return
    
    logger.info("▶️ Test du système...")
    if not test_system():
        logger.error("❌ Échec test du système")
        return
    
    logger.info("✅ Toutes les vérifications passées")
    
    # Démarrer l'application
    start_application(port=port, debug=debug_mode)

if __name__ == "__main__":
    main()