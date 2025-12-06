from PyQt5.QtWidgets import QMainWindow, QTabWidget, QStatusBar, QToolBar, QLabel
from PyQt5.QtCore import Qt
import logging
from ..network.api_client import ApiClient
from ..network.websocket_client import WebSocketClient
from .document_window import DocumentWindow
from .login_window import LoginWindow

logger = logging.getLogger(__name__)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.api_client = ApiClient()
        self.ws_client = None
        self.current_user = None
        
        self.setWindowTitle("Secure Document Flow")
        self.setGeometry(100, 100, 1200, 800)
        
        self.setup_ui()
        self.show_login()
    
    def setup_ui(self):
        """Настройка интерфейса"""
        # Центральный виджет
        self.tab_widget = QTabWidget()
        self.setCentralWidget(self.tab_widget)
        
        # Панель инструментов
        toolbar = QToolBar()
        self.addToolBar(toolbar)
        
        # Статусбар
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        # Информация о пользователе
        self.user_info_label = QLabel()
        self.status_bar.addPermanentWidget(self.user_info_label)
    
    def show_login(self):
        """Показать окно авторизации"""
        self.login_window = LoginWindow(self.api_client)
        self.login_window.login_successful.connect(self.on_login_successful)
        self.login_window.show()
    
    def on_login_successful(self, user_data):
        """Обработка успешного входа"""
        self.current_user = user_data
        self.user_info_label.setText(f"Пользователь: {user_data['username']}")
        
        # Инициализация WebSocket
        self.ws_client = WebSocketClient(user_data['token'])
        self.ws_client.connected.connect(self.on_ws_connected)
        self.ws_client.document_received.connect(self.on_document_received)
        self.ws_client.connect()
        
        # Настройка интерфейса
        self.setup_interface()
        
        self.login_window.close()
        self.show()
    
    def setup_interface(self):
        """Настройка интерфейса после входа"""
        self.tab_widget.clear()
        
        # Добавление вкладок
        document_window = DocumentWindow(self.api_client, self.current_user, self.ws_client)
        self.tab_widget.addTab(document_window, "Документы")
        
        # Добавьте другие вкладки по необходимости
        # inbox_window = InboxWindow(self.api_client, self.current_user)
        # self.tab_widget.addTab(inbox_window, "Входящие")
    
    def on_ws_connected(self):
        """Обработка подключения WebSocket"""
        logger.info("WebSocket connected successfully")
    
    def on_document_received(self, data):
        """Обработка полученного документа"""
        # Показать уведомление
        from PyQt5.QtWidgets import QMessageBox
        QMessageBox.information(
            self,
            "Новый документ",
            f"Получен новый документ: {data.get('document_title', 'Без названия')}"
        )
    
    def closeEvent(self, event):
        """Обработка закрытия приложения"""
        if self.ws_client:
            self.ws_client.disconnect()
        super().closeEvent(event)