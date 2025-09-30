from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import json
import os
import sqlite3
import secrets
from datetime import datetime
import logging
import traceback
import requests

# Configuration du logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# Configuration des chemins
DB_PATH = 'waveai_users.db'
KEYS_DIR = 'user_keys'

# Créer le dossier pour les clés si nécessaire
os.makedirs(KEYS_DIR, exist_ok=True)

class APIKeyManager:
    """Gestionnaire robuste des clés API avec persistance - Version HTTP pure"""
    
    def __init__(self):
        self.init_database()
    
    def init_database(self):
        """Initialise la base de données"""
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            # Table pour les utilisateurs
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT UNIQUE NOT NULL,
                    name TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Table pour les clés API
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS api_keys (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_email TEXT NOT NULL,
                    provider TEXT NOT NULL,
                    api_key TEXT NOT NULL,
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_email) REFERENCES users (email)
                )
            ''')
            
            # Table pour les tests d'API
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS api_tests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_email TEXT NOT NULL,
                    provider TEXT NOT NULL,
                    test_result TEXT NOT NULL,
                    test_status BOOLEAN NOT NULL,
                    test_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    error_message TEXT
                )
            ''')
            
            conn.commit()
            conn.close()
            logger.info("Base de données initialisée avec succès")
            
        except Exception as e:
            logger.error(f"Erreur lors de l'initialisation de la DB: {str(e)}")
            raise e
    
    def save_api_keys(self, user_email, keys_data):
        """Sauvegarde les clés API pour un utilisateur"""
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            # Supprimer les anciennes clés
            cursor.execute('DELETE FROM api_keys WHERE user_email = ?', (user_email,))
            
            # Insérer les nouvelles clés
            for provider, api_key in keys_data.items():
                if api_key and api_key.strip():
                    cursor.execute('''
                        INSERT INTO api_keys (user_email, provider, api_key, updated_at)
                        VALUES (?, ?, ?, ?)
                    ''', (user_email, provider, api_key.strip(), datetime.now()))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Clés API sauvegardées pour {user_email}: {list(keys_data.keys())}")
            return True
            
        except Exception as e:
            logger.error(f"Erreur lors de la sauvegarde des clés: {str(e)}")
            return False
    
    def get_api_keys(self, user_email):
        """Récupère les clés API d'un utilisateur"""
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT provider, api_key FROM api_keys 
                WHERE user_email = ? AND is_active = 1
            ''', (user_email,))
            
            results = cursor.fetchall()
            conn.close()
            
            keys = {provider: api_key for provider, api_key in results}
            logger.info(f"Clés récupérées pour {user_email}: {list(keys.keys())}")
            return keys
            
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des clés: {str(e)}")
            return {}
    
    def test_api_key(self, provider, api_key):
        """Test une clé API selon le provider - Version HTTP pure"""
        try:
            if provider == 'openai':
                return self._test_openai_http(api_key)
            elif provider == 'anthropic':
                return self._test_anthropic_http(api_key)
            elif provider == 'huggingface':
                return self._test_huggingface_http(api_key)
            else:
                return False, f"Provider {provider} non supporté"
                
        except Exception as e:
            logger.error(f"Erreur lors du test {provider}: {str(e)}")
            return False, str(e)
    
    def _test_openai_http(self, api_key):
        """Test de la clé OpenAI via HTTP direct"""
        try:
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": "gpt-3.5-turbo",
                "messages": [{"role": "user", "content": "Test"}],
                "max_tokens": 5
            }
            
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=data,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('choices'):
                    return True, "OpenAI API fonctionnelle"
                else:
                    return False, "Réponse OpenAI invalide"
            elif response.status_code == 401:
                return False, "Clé API OpenAI invalide"
            elif response.status_code == 429:
                return False, "Limite de taux OpenAI atteinte"
            else:
                error_data = response.json() if response.content else {}
                error_msg = error_data.get('error', {}).get('message', f'HTTP {response.status_code}')
                return False, f"Erreur OpenAI: {error_msg}"
                
        except Exception as e:
            return False, f"Erreur OpenAI: {str(e)}"
    
    def _test_anthropic_http(self, api_key):
        """Test de la clé Anthropic via HTTP direct"""
        try:
            headers = {
                "x-api-key": api_key,
                "content-type": "application/json",
                "anthropic-version": "2023-06-01"
            }
            
            data = {
                "model": "claude-3-haiku-20240307",
                "max_tokens": 5,
                "messages": [{"role": "user", "content": "Test"}]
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
                    return True, "Anthropic API fonctionnelle"
                else:
                    return False, "Réponse Anthropic invalide"
            elif response.status_code == 401:
                return False, "Clé API Anthropic invalide"
            elif response.status_code == 429:
                return False, "Limite de taux Anthropic atteinte"
            else:
                error_data = response.json() if response.content else {}
                error_msg = error_data.get('error', {}).get('message', f'HTTP {response.status_code}')
                return False, f"Erreur Anthropic: {error_msg}"
                
        except Exception as e:
            return False, f"Erreur Anthropic: {str(e)}"
    
    def _test_huggingface_http(self, api_key):
        """Test de la clé Hugging Face via HTTP direct"""
        try:
            headers = {"Authorization": f"Bearer {api_key}"}
            
            response = requests.post(
                "https://api-inference.huggingface.co/models/microsoft/DialoGPT-medium",
                headers=headers,
                json={"inputs": "Test"},
                timeout=10
            )
            
            if response.status_code == 200:
                return True, "Hugging Face API fonctionnelle"
            elif response.status_code == 401:
                return False, "Token Hugging Face invalide"
            elif response.status_code == 429:
                return False, "Limite de taux Hugging Face atteinte"
            else:
                return False, f"Erreur HTTP {response.status_code}"
                
        except Exception as e:
            return False, f"Erreur Hugging Face: {str(e)}"
    
    def save_test_result(self, user_email, provider, success, message, error=None):
        """Sauvegarde le résultat d'un test d'API"""
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO api_tests (user_email, provider, test_result, test_status, error_message)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_email, provider, message, success, error))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"Erreur sauvegarde test: {str(e)}")

# Instance globale du gestionnaire
api_manager = APIKeyManager()

class AIAgent:
    """Agent IA avec accès aux clés API - Version HTTP pure"""
    
    def __init__(self, name, role, user_email):
        self.name = name
        self.role = role
        self.user_email = user_email
        self.api_keys = api_manager.get_api_keys(user_email)
    
    def get_response(self, message):
        """Génère une réponse IA réelle"""
        try:
            # Prioriser OpenAI si disponible
            if 'openai' in self.api_keys:
                return self._get_openai_response_http(message)
            elif 'anthropic' in self.api_keys:
                return self._get_anthropic_response_http(message)
            elif 'huggingface' in self.api_keys:
                return self._get_huggingface_response_http(message)
            else:
                return "❌ Aucune clé API configurée. Veuillez configurer vos clés dans les paramètres."
                
        except Exception as e:
            logger.error(f"Erreur agent {self.name}: {str(e)}")
            return f"❌ Erreur lors de la génération de la réponse: {str(e)}"
    
    def _get_openai_response_http(self, message):
        """Réponse via OpenAI HTTP direct"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_keys['openai']}",
                "Content-Type": "application/json"
            }
            
            system_prompt = self._get_system_prompt()
            
            data = {
                "model": "gpt-3.5-turbo",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message}
                ],
                "max_tokens": 500,
                "temperature": 0.7
            }
            
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('choices'):
                    return result['choices'][0]['message']['content']
                else:
                    return "Erreur: Réponse OpenAI vide"
            else:
                return f"Erreur OpenAI HTTP {response.status_code}"
                
        except Exception as e:
            raise Exception(f"Erreur OpenAI: {str(e)}")
    
    def _get_anthropic_response_http(self, message):
        """Réponse via Anthropic HTTP direct"""
        try:
            headers = {
                "x-api-key": self.api_keys['anthropic'],
                "content-type": "application/json",
                "anthropic-version": "2023-06-01"
            }
            
            system_prompt = self._get_system_prompt()
            full_message = f"{system_prompt}\n\nUtilisateur: {message}"
            
            data = {
                "model": "claude-3-haiku-20240307",
                "max_tokens": 500,
                "messages": [{"role": "user", "content": full_message}]
            }
            
            response = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('content'):
                    return result['content'][0]['text']
                else:
                    return "Erreur: Réponse Anthropic vide"
            else:
                return f"Erreur Anthropic HTTP {response.status_code}"
                
        except Exception as e:
            raise Exception(f"Erreur Anthropic: {str(e)}")
    
    def _get_huggingface_response_http(self, message):
        """Réponse via Hugging Face HTTP direct"""
        try:
            headers = {"Authorization": f"Bearer {self.api_keys['huggingface']}"}
            
            response = requests.post(
                "https://api-inference.huggingface.co/models/microsoft/DialoGPT-medium",
                headers=headers,
                json={"inputs": f"{self.role}: {message}"},
                timeout=15
            )
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    return result[0].get('generated_text', 'Réponse générée par IA')
                else:
                    return "Réponse générée via Hugging Face"
            else:
                return f"Erreur Hugging Face HTTP {response.status_code}"
                
        except Exception as e:
            raise Exception(f"Erreur Hugging Face: {str(e)}")
    
    def _get_system_prompt(self):
        """Prompt système spécifique à chaque agent"""
        prompts = {
            'Alex': "Tu es Alex, un assistant IA spécialisé dans la productivité et l'organisation. Tu aides avec les emails, la gestion du temps et les tâches professionnelles.",
            'Lina': "Tu es Lina, une experte LinkedIn qui aide avec le networking professionnel, l'optimisation de profil et les stratégies de carrière.",
            'Marco': "Tu es Marco, un spécialiste des réseaux sociaux qui aide avec le marketing digital, la création de contenu et l'engagement communautaire.",
            'Sofia': "Tu es Sofia, une assistante calendrier qui aide avec la planification, la gestion d'agenda et l'organisation d'événements.",
            'Kai': "Tu es Kai, un assistant conversationnel général qui peut aider sur divers sujets avec une approche amicale et informative."
        }
        return prompts.get(self.name, "Tu es un assistant IA utile et bienveillant.")

# Routes Flask
@app.route('/')
def index():
    """Page d'accueil"""
    if 'user_email' not in session:
        return redirect(url_for('login'))
    return render_template('chat.html')

@app.route('/login')
def login():
    """Page de connexion simple"""
    return render_template('login.html')

@app.route('/auth', methods=['POST'])
def auth():
    """Authentification simple"""
    email = request.json.get('email')
    name = request.json.get('name', email)
    
    if email:
        # Créer l'utilisateur s'il n'existe pas
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR IGNORE INTO users (email, name) VALUES (?, ?)
            ''', (email, name))
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Erreur création utilisateur: {str(e)}")
        
        session['user_email'] = email
        session['user_name'] = name
        return jsonify({'success': True})
    
    return jsonify({'success': False, 'error': 'Email requis'})

@app.route('/settings')
def settings():
    """Page des paramètres"""
    if 'user_email' not in session:
        return redirect(url_for('login'))
    return render_template('settings.html')

@app.route('/api/save_keys', methods=['POST'])
def save_keys():
    """Sauvegarde les clés API"""
    try:
        if 'user_email' not in session:
            return jsonify({'success': False, 'error': 'Non connecté'})
        
        keys_data = request.json
        user_email = session['user_email']
        
        # Sauvegarder les clés
        success = api_manager.save_api_keys(user_email, keys_data)
        
        if success:
            return jsonify({'success': True, 'message': 'Clés sauvegardées avec succès'})
        else:
            return jsonify({'success': False, 'error': 'Erreur lors de la sauvegarde'})
    
    except Exception as e:
        logger.error(f"Erreur sauvegarde clés: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/test_keys', methods=['POST'])
def test_keys():
    """Test les clés API"""
    try:
        if 'user_email' not in session:
            return jsonify({'success': False, 'error': 'Non connecté'})
        
        user_email = session['user_email']
        keys_data = request.json
        
        results = {}
        
        for provider, api_key in keys_data.items():
            if api_key and api_key.strip():
                success, message = api_manager.test_api_key(provider, api_key)
                results[provider] = {
                    'success': success,
                    'message': message
                }
                
                # Sauvegarder le résultat du test
                api_manager.save_test_result(user_email, provider, success, message)
            else:
                results[provider] = {
                    'success': False,
                    'message': 'Clé API manquante'
                }
        
        return jsonify({'success': True, 'results': results})
    
    except Exception as e:
        logger.error(f"Erreur test clés: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/get_keys', methods=['GET'])
def get_keys():
    """Récupère les clés API de l'utilisateur"""
    try:
        if 'user_email' not in session:
            return jsonify({'success': False, 'error': 'Non connecté'})
        
        user_email = session['user_email']
        keys = api_manager.get_api_keys(user_email)
        
        # Masquer les clés pour la sécurité (montrer seulement les 4 derniers caractères)
        masked_keys = {}
        for provider, key in keys.items():
            if len(key) > 8:
                masked_keys[provider] = '*' * (len(key) - 4) + key[-4:]
            else:
                masked_keys[provider] = '*' * len(key)
        
        return jsonify({'success': True, 'keys': masked_keys, 'has_keys': len(keys) > 0})
    
    except Exception as e:
        logger.error(f"Erreur récupération clés: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/chat', methods=['POST'])
def chat():
    """Endpoint principal du chat avec les agents"""
    try:
        if 'user_email' not in session:
            return jsonify({'error': 'Non connecté'})
        
        data = request.json
        message = data.get('message', '')
        agent_name = data.get('agent', 'Kai')
        user_email = session['user_email']
        
        # Créer l'agent
        agent = AIAgent(agent_name, agent_name, user_email)
        
        # Vérifier si des clés API sont configurées
        if not agent.api_keys:
            return jsonify({
                'response': '❌ Aucune clé API configurée. Veuillez configurer vos clés dans les paramètres pour utiliser les agents IA.',
                'agent': agent_name,
                'has_keys': False
            })
        
        # Générer la réponse
        response = agent.get_response(message)
        
        return jsonify({
            'response': response,
            'agent': agent_name,
            'has_keys': True,
            'available_providers': list(agent.api_keys.keys())
        })
    
    except Exception as e:
        logger.error(f"Erreur chat: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({'error': f'Erreur lors de la génération de la réponse: {str(e)}'})

@app.route('/api/status', methods=['GET'])
def status():
    """Status de l'application et des APIs"""
    try:
        if 'user_email' not in session:
            return jsonify({'authenticated': False})
        
        user_email = session['user_email']
        keys = api_manager.get_api_keys(user_email)
        
        return jsonify({
            'authenticated': True,
            'user_email': user_email,
            'has_keys': len(keys) > 0,
            'providers': list(keys.keys()),
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        logger.error(f"Erreur status: {str(e)}")
        return jsonify({'error': str(e)})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)