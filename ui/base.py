import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QSpacerItem, QSizePolicy, QFrame, QCheckBox
)
from PyQt5.QtGui import QFont, QPixmap, QIcon
from PyQt5.QtCore import Qt

class BaseWindow(QMainWindow):
    def __init__(self, titulo_ventana, tamano=(800, 600)):
        super().__init__()
        self.setWindowTitle(titulo_ventana)
        self.resize(*tamano)
        self.modo_oscuro = False
        
        # Widget central
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        # Layout principal
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(15)
        
        # Cabecera
        self.header_layout = QHBoxLayout()
        
        # Logo
        self.logo_label = QLabel()
        logo_pixmap = QPixmap("assets/logo.png")
        self.logo_label.setPixmap(logo_pixmap.scaled(100, 100, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        self.header_layout.addWidget(self.logo_label)
        
        # Título
        self.titulo = QLabel("SISTEMA DE FACTURACIÓN")
        self.titulo.setFont(QFont("Segoe UI", 18, QFont.Bold))
        self.titulo.setStyleSheet("color: #0d47a1;")
        self.titulo.setAlignment(Qt.AlignCenter)
        self.header_layout.addWidget(self.titulo, 1)
        
        self.main_layout.addLayout(self.header_layout)
        
        # Línea separadora
        self.separator = QFrame()
        self.separator.setFrameShape(QFrame.HLine)
        self.separator.setFrameShadow(QFrame.Sunken)
        self.separator.setStyleSheet("background-color: #0d47a1;")
        self.main_layout.addWidget(self.separator)
        
        # Contenido
        self.content_layout = QVBoxLayout()
        self.content_layout.setContentsMargins(10, 10, 10, 10)
        self.content_layout.setSpacing(10)
        
        # Botón para volver al menú
        self.btn_volver = QPushButton("↩ VOLVER AL MENÚ")
        self.btn_volver.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.btn_volver.setCursor(Qt.PointingHandCursor)
        self.btn_volver.setStyleSheet(self.estilo_boton())
        self.btn_volver.clicked.connect(self.volver_menu)
        
        # Aplicar estilos iniciales
        self.setStyleSheet(self.estilos_claros())
    
    def finalizar_ui(self):
        """Finaliza la configuración de la UI añadiendo el botón de volver y el layout de contenido"""
        self.main_layout.addLayout(self.content_layout)
        self.main_layout.addWidget(self.btn_volver)
    
    def volver_menu(self):
        """Vuelve al menú principal sin crear una nueva instancia"""
        # Cerrar ventana actual
        self.close()
        
        # Verificar si ya existe una instancia del menú principal
        from PyQt5.QtWidgets import QApplication
        
        for widget in QApplication.topLevelWidgets():
            if widget.windowTitle() == "MENÚ PRINCIPAL - FACTURACIÓN":
                widget.show()
                widget.activateWindow()
                return
        
        # Si no existe, crear una nueva instancia
        from ui.menu import MenuPrincipal
        self.menu_principal = MenuPrincipal()
        self.menu_principal.show()
    
    def estilo_boton(self):
        """Devuelve el estilo CSS para los botones"""
        return """
            QPushButton {
                background-color: #1976D2;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px;
                margin: 5px;
            }
            QPushButton:hover {
                background-color: #1565C0;
            }
            QPushButton:pressed {
                background-color: #0D47A1;
            }
        """
    
    def estilo_input(self):
        """Devuelve el estilo CSS para los inputs"""
        return """
            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit {
                border: 1px solid #BBDEFB;
                border-radius: 5px;
                padding: 5px;
                background-color: white;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QTextEdit:focus {
                border: 2px solid #2196F3;
            }
        """
    
    def toggle_modo_oscuro(self, estado):
        """Cambia entre modo claro y oscuro"""
        if estado == Qt.Checked:
            self.setStyleSheet(self.estilos_oscuros())
            self.modo_oscuro = True
            
            # Actualizar estilos específicos para modo oscuro
            self.titulo.setStyleSheet("color: #64B5F6;")
            
            # Propagar el cambio a todas las ventanas abiertas
            from PyQt5.QtWidgets import QApplication
            for widget in QApplication.topLevelWidgets():
                if isinstance(widget, BaseWindow) and widget != self:
                    widget.modo_oscuro = True
                    widget.setStyleSheet(widget.estilos_oscuros())
                    widget.titulo.setStyleSheet("color: #64B5F6;")
        else:
            self.setStyleSheet(self.estilos_claros())
            self.modo_oscuro = False
            
            # Actualizar estilos específicos para modo claro
            self.titulo.setStyleSheet("color: #0d47a1;")
            
            # Propagar el cambio a todas las ventanas abiertas
            from PyQt5.QtWidgets import QApplication
            for widget in QApplication.topLevelWidgets():
                if isinstance(widget, BaseWindow) and widget != self:
                    widget.modo_oscuro = False
                    widget.setStyleSheet(widget.estilos_claros())
                    widget.titulo.setStyleSheet("color: #0d47a1;")
    
    def estilos_claros(self):
        """Devuelve los estilos para el modo claro"""
        return """
            QWidget {
                background-color: #f0f4f7;
                color: #333333;
            }
            QLabel {
                color: #333333;
            }
            QTableWidget {
                background-color: white;
                alternate-background-color: #f9f9f9;
            }
            QHeaderView::section {
                background-color: #0D47A1;
                color: white;
                padding: 5px;
                border: 1px solid #0D47A1;
            }
        """
    
    def estilos_oscuros(self):
        """Devuelve los estilos para el modo oscuro"""
        return """
            QWidget {
                background-color: #2c2c2c;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
            }
            QTableWidget {
                background-color: #3c3c3c;
                alternate-background-color: #444444;
                color: white;
                gridline-color: #5c5c5c;
            }
            QHeaderView::section {
                background-color: #1565C0;
                color: white;
                padding: 5px;
                border: 1px solid #1565C0;
            }
            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit {
                background-color: #3c3c3c;
                color: white;
                border: 1px solid #5c5c5c;
            }
            QCheckBox {
                color: white;
            }
        """
