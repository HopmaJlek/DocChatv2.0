import requests
import logging
from ..config import config
from ..utils.crypto import save_token, load_token, clear_token

logger = logging.getLogger(__name__)

class ApiClient:
    def __init__(self):
        self.base_url = config.BASE_URL
        self.token = load_token()
        self.session = requests.Session()
        if self.token:
            self.session.headers.update({'Authorization': f'Bearer {self.token}'})
    
    def _make_request(self, method, endpoint, **kwargs):
        """Универсальный метод для выполнения запросов"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"Request failed: {method} {url} - {str(e)}")
            raise
    
    def login(self, username, password):
        """Аутентификация"""
        try:
            data = {'username': username, 'password': password}
            result = self._make_request('POST', '/auth/login', json=data)
            
            self.token = result.get('token')
            save_token(self.token)
            self.session.headers.update({'Authorization': f'Bearer {self.token}'})
            
            return True, result
        except Exception as e:
            return False, str(e)
    
    def logout(self):
        """Выход из системы"""
        clear_token()
        self.token = None
        self.session.headers.pop('Authorization', None)
    
    def get_documents(self, filters=None):
        """Получение списка документов"""
        try:
            params = filters or {}
            return self._make_request('GET', '/documents', params=params)
        except Exception as e:
            logger.error(f"Failed to get documents: {str(e)}")
            return []
    
    def create_document(self, document_data, files=None):
        """Создание документа"""
        try:
            data = document_data.copy()
            if files:
                return self._make_request('POST', '/documents', data=data, files=files)
            else:
                return self._make_request('POST', '/documents', json=data)
        except Exception as e:
            logger.error(f"Failed to create document: {str(e)}")
            return None
    
    # ... остальные методы аналогично