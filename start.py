#!/usr/bin/env python3
"""
Script de démarrage pour WaveAI v4
Lance l'application avec toutes les vérifications nécessaires
"""

import os
import sys
import subprocess
import logging
from datetime import datetime

# Configuration du logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_requirements():
    """Vérifie et installe les dépendances"""
    logger.info("🔍 Vérification des dépendances...")
    
    try:
        # Vérifier si pip est disponible
        subprocess.run([sys.executable, '-m', 'pip', '--version'], 
                      check=True, capture_output=True)
        
        # Installer les dépendances
        logger.info("📦 Installation des dépendances...")
        result = subprocess.run([
            sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info("✅ Dépendances installées avec succès")
            return True
        else:
            logger.error(f"❌ Erreur installation: {result.stderr}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Erreur vérification dépendances: {str(e)}")
        return False

def check_system():
    """Vérifie que le système est prêt"""
    logger.info("🔍 Vérification du système...")
    
    # Vérifier les fichiers essentiels
    essential_files = [
        'app.py',
        'requirements.txt',
        'templates/login.html',
        'templates/chat.html',
        'templates/settings.html'
    ]
    
    for file_path in essential_files:
        if not os.path.exists(file_path):
            logger.error(f"❌ Fichier manquant: {file_path}")
            return False
    
    logger.info("✅ Tous les fichiers essentiels présents")
    
    # Vérifier les permissions
    try:
        # Créer le dossier pour les clés utilisateurs
        os.makedirs('user_keys', exist_ok=True)
        logger.info("✅ Dossier user_keys créé")
        
        # Tester l'écriture
        test_file = 'test_write.tmp'
        with open(test_file, 'w') as f:
            f.write('test')
        os.remove(test_file)
        logger.info("✅ Permissions d'écriture OK")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Erreur permissions: {str(e)}")
        return False

def start_application(port=5000, debug=False):
    """Lance l'application Flask"""
    logger.info(f"🚀 Démarrage de WaveAI v4 sur le port {port}...")
    
    try:
        # Importer l'application
        from app import app
        
        # Configuration
        app.config['DEBUG'] = debug
        
        # Démarrer le serveur
        logger.info("✨ WaveAI v4 est prêt !")
        logger.info(f"🌐 Accédez à l'application: http://localhost:{port}")
        logger.info("🛑 Appuyez sur Ctrl+C pour arrêter")
        
        app.run(
            host='0.0.0.0',
            port=port,
            debug=debug,
            use_reloader=False  # Éviter les problèmes de double démarrage
        )
        
    except KeyboardInterrupt:
        logger.info("\n🛑 Application arrêtée par l'utilisateur")
    except Exception as e:
        logger.error(f"❌ Erreur démarrage: {str(e)}")
        return False
    
    return True

def main():
    """Point d'entrée principal"""
    print("🌊 WaveAI v4 - Démarrage")
    print("=" * 40)
    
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
    steps = [
        ("Vérification système", check_system),
        ("Installation dépendances", check_requirements)
    ]
    
    for step_name, step_func in steps:
        logger.info(f"▶️ {step_name}...")
        if not step_func():
            logger.error(f"❌ Échec: {step_name}")
            return
    
    logger.info("✅ Toutes les vérifications passées")
    
    # Démarrer l'application
    start_application(port=port, debug=debug_mode)

if __name__ == "__main__":
    main()