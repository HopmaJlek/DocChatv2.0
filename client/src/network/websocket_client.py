import websocket
import json
import threading
import logging
from PyQt5.QtCore import QObject, pyqtSignal
from ..config import config

logger = logging.getLogger(__name__)

class WebSocketClient(QObject):
    connected = pyqtSignal()
    disconnected = pyqtSignal()
    message_received = pyqtSignal(dict)
    document_received = pyqtSignal(dict)
    notification_received = pyqtSignal(dict)
    
    def __init__(self, token):
        super().__init__()
        self.token = token
        self.ws = None
        self.is_connected = False
        
    def connect(self):
        """Подключение к WebSocket серверу"""
        try:
            self.ws = websocket.WebSocketApp(
                config.WS_URL,
                on_open=self._on_open,
                on_message=self._on_message,
                on_error=self._on_error,
                on_close=self._on_close
            )
            
            # Запускаем в отдельном потоке
            self.thread = threading.Thread(target=self.ws.run_forever)
            self.thread.daemon = True
            self.thread.start()
            
        except Exception as e:
            logger.error(f"Failed to connect WebSocket: {str(e)}")
    
    def _on_open(self, ws):
        """Обработка открытия соединения"""
        logger.info("WebSocket connected")
        self.is_connected = True
        
        # Аутентификация
        auth_data = {
            'event': 'authenticate',
            'token': self.token
        }
        ws.send(json.dumps(auth_data))
        
        self.connected.emit()
    
    def _on_message(self, ws, message):
        """Обработка входящих сообщений"""
        try:
            data = json.loads(message)
            self.message_received.emit(data)
            
            # Обработка конкретных событий
            if data.get('event') == 'document_received':
                self.document_received.emit(data)
            elif data.get('event') == 'notification':
                self.notification_received.emit(data)
                
        except Exception as e:
            logger.error(f"Failed to process message: {str(e)}")
    
    def _on_error(self, ws, error):
        """Обработка ошибок"""
        logger.error(f"WebSocket error: {str(error)}")
    
    def _on_close(self, ws, close_status_code, close_msg):
        """Обработка закрытия соединения"""
        logger.info("WebSocket disconnected")
        self.is_connected = False
        self.disconnected.emit()
    
    def send_message(self, event, data):
        """Отправка сообщения"""
        if self.ws and self.is_connected:
            message = {
                'event': event,
                'data': data
            }
            self.ws.send(json.dumps(message))
    
    def disconnect(self):
        """Отключение от сервера"""
        if self.ws:
            self.ws.close()