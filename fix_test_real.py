#!/usr/bin/env python3
"""
Test direct des APIs avec gestion des erreurs robuste
"""

def test_openai_direct(api_key):
    """Test direct OpenAI avec version 0.28.1"""
    try:
        import subprocess
        import sys
        
        # Force la réinstallation de la version 0.28.1
        subprocess.check_call([sys.executable, '-m', 'pip', 'uninstall', 'openai', '-y'], 
                            capture_output=True)
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'openai==0.28.1'], 
                            capture_output=True)
        
        # Import avec la bonne version
        import openai
        
        # Configuration
        openai.api_key = api_key
        
        # Test
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Dis juste 'Hello'"}],
            max_tokens=5
        )
        
        if response and response.choices:
            return True, f"OpenAI OK: {response.choices[0].message.content}"
        else:
            return False, "Réponse vide"
            
    except Exception as e:
        error_str = str(e)
        if "Incorrect API key" in error_str:
            return False, "Clé API invalide"
        elif "insufficient_quota" in error_str:
            return False, "Quota épuisé"
        else:
            return False, f"Erreur: {error_str}"

def test_anthropic_direct(api_key):
    """Test direct Anthropic"""
    try:
        import requests
        
        headers = {
            "x-api-key": api_key,
            "content-type": "application/json",
            "anthropic-version": "2023-06-01"
        }
        
        data = {
            "model": "claude-3-haiku-20240307",
            "max_tokens": 5,
            "messages": [{"role": "user", "content": "Dis juste 'Hello'"}]
        }
        
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers=headers,
            json=data,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('content'):
                return True, f"Anthropic OK: {result['content'][0]['text']}"
            else:
                return False, "Réponse vide"
        elif response.status_code == 401:
            return False, "Clé API invalide"
        else:
            return False, f"HTTP {response.status_code}"
            
    except Exception as e:
        return False, f"Erreur: {str(e)}"

def test_huggingface_direct(api_key):
    """Test direct Hugging Face"""
    try:
        import requests
        
        headers = {"Authorization": f"Bearer {api_key}"}
        
        response = requests.post(
            "https://api-inference.huggingface.co/models/microsoft/DialoGPT-medium",
            headers=headers,
            json={"inputs": "Hello"},
            timeout=10
        )
        
        if response.status_code == 200:
            return True, "Hugging Face OK"
        elif response.status_code == 401:
            return False, "Token invalide"
        else:
            return False, f"HTTP {response.status_code}"
            
    except Exception as e:
        return False, f"Erreur: {str(e)}"

def main():
    """Test interactif avec vraies clés"""
    print("🔧 TEST DIRECT DES APIs")
    print("=" * 30)
    
    # Test OpenAI
    openai_key = input("Clé OpenAI (ou Enter pour ignorer): ").strip()
    if openai_key:
        print("Testing OpenAI...", end="")
        success, msg = test_openai_direct(openai_key)
        print(f" {'✅' if success else '❌'} {msg}")
    
    # Test Anthropic
    anthropic_key = input("Clé Anthropic (ou Enter pour ignorer): ").strip()
    if anthropic_key:
        print("Testing Anthropic...", end="")
        success, msg = test_anthropic_direct(anthropic_key)
        print(f" {'✅' if success else '❌'} {msg}")
    
    # Test Hugging Face
    hf_key = input("Token Hugging Face (ou Enter pour ignorer): ").strip()
    if hf_key:
        print("Testing Hugging Face...", end="")
        success, msg = test_huggingface_direct(hf_key)
        print(f" {'✅' if success else '❌'} {msg}")
    
    print("\n✅ Tests terminés !")

if __name__ == "__main__":
    main()