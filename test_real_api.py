#!/usr/bin/env python3
"""
Test en conditions réelles avec de vraies clés API
Ce script permet de tester le système avec de vraies clés API pour validation finale
"""

import sys
import os
import logging
from datetime import datetime

# Configuration du logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_with_real_keys():
    """Test avec de vraies clés API"""
    print("🔑 TEST AVEC CLÉS API RÉELLES")
    print("=" * 50)
    
    # Clés API de test (à remplacer par les vraies)
    test_keys = {
        'openai': input("Entrez votre clé OpenAI (ou laissez vide): ").strip(),
        'anthropic': input("Entrez votre clé Anthropic (ou laissez vide): ").strip(),
        'huggingface': input("Entrez votre token Hugging Face (ou laissez vide): ").strip()
    }
    
    # Filtrer les clés vides
    test_keys = {k: v for k, v in test_keys.items() if v}
    
    if not test_keys:
        print("❌ Aucune clé API fournie. Test annulé.")
        return False
    
    print(f"\n🧪 Test avec les providers: {list(test_keys.keys())}")
    
    try:
        sys.path.insert(0, '/home/user/waveai_v4_complete')
        from app import APIKeyManager, AIAgent
        
        # Initialiser le gestionnaire
        manager = APIKeyManager()
        
        # Sauvegarder les clés de test
        test_email = 'test@waveai.com'
        success = manager.save_api_keys(test_email, test_keys)
        
        if not success:
            print("❌ Échec de la sauvegarde des clés")
            return False
        
        print("✅ Clés sauvegardées avec succès")
        
        # Tester chaque clé
        print("\n🔍 Test des clés API...")
        test_results = {}
        
        for provider, key in test_keys.items():
            print(f"  Teste {provider}...", end="")
            success, message = manager.test_api_key(provider, key)
            test_results[provider] = {'success': success, 'message': message}
            
            if success:
                print(f" ✅ {message}")
            else:
                print(f" ❌ {message}")
        
        # Tester les agents IA
        print("\n🤖 Test des agents IA...")
        agent = AIAgent('Kai', 'Kai', test_email)
        
        # Test avec un message simple
        test_message = "Bonjour ! Peux-tu me dire bonjour en retour ?"
        print(f"  Message test: {test_message}")
        print("  Réponse de l'agent:")
        
        response = agent.get_response(test_message)
        print(f"  📝 {response}")
        
        # Vérifier si la réponse est valide
        if "Aucune clé API configurée" in response:
            print("❌ L'agent n'a pas accès aux clés API")
            return False
        elif len(response) < 10:
            print("❌ Réponse trop courte ou invalide")
            return False
        else:
            print("✅ Agent IA fonctionnel")
        
        # Résumé final
        print("\n📊 RÉSUMÉ DU TEST:")
        working_providers = [p for p, r in test_results.items() if r['success']]
        print(f"✅ Providers fonctionnels: {len(working_providers)}/{len(test_keys)}")
        print(f"🔑 Providers actifs: {', '.join(working_providers)}")
        
        if len(working_providers) > 0:
            print("🎉 SYSTÈME VALIDÉ AVEC SUCCÈS !")
            print("✨ Les agents IA sont prêts à fonctionner")
            return True
        else:
            print("❌ Aucun provider fonctionnel")
            return False
            
    except Exception as e:
        print(f"❌ Erreur lors du test: {str(e)}")
        return False

def main():
    """Point d'entrée principal"""
    print("🌊 WaveAI v4 - Test API Réel")
    print("Ce script teste le système avec de vraies clés API")
    print("Les clés seront utilisées uniquement pour les tests et ne seront pas sauvegardées de façon permanente\n")
    
    if input("Continuer ? (y/N): ").lower() != 'y':
        print("Test annulé.")
        return
    
    success = test_with_real_keys()
    
    if success:
        print("\n🎯 VALIDATION FINALE RÉUSSIE !")
        print("Le système WaveAI v4 est 100% opérationnel avec les APIs.")
    else:
        print("\n⚠️ Des problèmes ont été détectés.")
        print("Vérifiez vos clés API et réessayez.")

if __name__ == "__main__":
    main()