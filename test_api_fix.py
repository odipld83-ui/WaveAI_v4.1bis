#!/usr/bin/env python3
"""
Test spécifique pour vérifier la correction du problème OpenAI
"""

import sys
import os
import logging

# Configuration du logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_openai_fix():
    """Test spécifique de la correction OpenAI"""
    print("🔧 TEST DE LA CORRECTION OPENAI")
    print("=" * 40)
    
    try:
        # Tester l'importation d'OpenAI
        print("1. Test importation OpenAI...")
        import openai
        print(f"   ✅ Version OpenAI: {openai.__version__}")
        
        # Tester la création du client
        print("2. Test création client OpenAI...")
        try:
            # Test avec une clé factice
            client = openai.OpenAI(api_key="sk-test-fake-key")
            print("   ✅ Client OpenAI créé sans erreur")
        except Exception as e:
            if "proxies" in str(e):
                print(f"   ❌ Erreur 'proxies' toujours présente: {str(e)}")
                return False
            else:
                print(f"   ✅ Erreur normale (clé invalide): {str(e)}")
        
        # Tester avec notre gestionnaire
        print("3. Test gestionnaire API...")
        sys.path.insert(0, '/home/user/waveai_v4_fixed')
        from app import APIKeyManager
        
        manager = APIKeyManager()
        
        # Test avec clé factice (doit échouer proprement)
        success, message = manager.test_api_key('openai', 'sk-test-fake-key')
        
        if "proxies" in message:
            print(f"   ❌ Erreur 'proxies' dans le gestionnaire: {message}")
            return False
        else:
            print(f"   ✅ Gestionnaire fonctionne: {message}")
        
        print("\n🎉 CORRECTION RÉUSSIE !")
        print("Le problème 'proxies' a été résolu.")
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors du test: {str(e)}")
        return False

def test_anthropic_fix():
    """Test de la librairie Anthropic"""
    print("\n🔧 TEST ANTHROPIC")
    print("=" * 20)
    
    try:
        import anthropic
        print(f"✅ Version Anthropic: {anthropic.__version__}")
        
        # Test client
        client = anthropic.Anthropic(api_key="sk-ant-test-fake")
        print("✅ Client Anthropic créé")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur Anthropic: {str(e)}")
        return False

def main():
    """Test principal"""
    print("🌊 WaveAI v4 - Test Correction API\n")
    
    # Installer les bonnes versions
    print("📦 Installation des bonnes versions...")
    os.system('pip install openai==1.35.0 anthropic==0.25.0 -q')
    
    # Tests
    openai_ok = test_openai_fix()
    anthropic_ok = test_anthropic_fix()
    
    print("\n" + "=" * 50)
    if openai_ok and anthropic_ok:
        print("🎯 TOUS LES TESTS RÉUSSIS !")
        print("La correction est opérationnelle.")
        return True
    else:
        print("❌ Des problèmes persistent.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)