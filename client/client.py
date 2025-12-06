#!/usr/bin/env python3
import sys
from PyQt5.QtWidgets import QApplication
from src.ui.main_window import MainWindow
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Secure Document Flow")
    
    window = MainWindow()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()