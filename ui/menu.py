import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QLabel, QSpacerItem,
    QSizePolicy, QHBoxLayout, QCheckBox
)
from PyQt5.QtGui import QFont, QPixmap
from PyQt5.QtCore import Qt
from ui.base import BaseWindow

class MenuPrincipal(BaseWindow):
    def __init__(self):
        super().__init__("MENÚ PRINCIPAL - FACTURACIÓN", (600, 550))
        self.titulo.setText("SISTEMA DE FACTURACIÓN")
        self.init_ui()
        self.finalizar_ui()

    def init_ui(self):
        # Espaciado
        self.content_layout.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Minimum, QSizePolicy.Expanding))

        # Botones de navegación
        botones = [
            ("CLIENTES", "listado_clientes.py", "👤"),
            ("PRODUCTOS", "listado_productos.py", "📦"),
            ("FACTURAS", "listado_facturas.py", "📄"),
        ]

        for texto, archivo, icono in botones:
            btn = QPushButton(f"{icono} {texto}")
            btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet(self.estilo_boton())
            btn.clicked.connect(lambda _, f=archivo: self.abrir_modulo(f))
            self.content_layout.addWidget(btn)

        # Botón de salir
        btn_salir = QPushButton("❌ SALIR")
        btn_salir.setFont(QFont("Segoe UI", 11, QFont.Bold))
        btn_salir.setCursor(Qt.PointingHandCursor)
        btn_salir.setStyleSheet(self.estilo_boton())
        btn_salir.clicked.connect(self.close)
        self.content_layout.addWidget(btn_salir)

        # Modo oscuro
        toggle_layout = QHBoxLayout()
        self.toggle_modo = QCheckBox(" MODO OSCURO")
        self.toggle_modo.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.toggle_modo.setStyleSheet("padding: 6px;")
        self.toggle_modo.stateChanged.connect(self.toggle_modo_oscuro)
        toggle_layout.addStretch()
        toggle_layout.addWidget(self.toggle_modo)
        
        self.content_layout.addLayout(toggle_layout)
        
        # Ocultar botón de volver al menú en la pantalla principal
        self.btn_volver.hide()

    def abrir_modulo(self, archivo):
        if archivo == "listado_clientes.py":
            from ui.cliente import ListadoClientes
            self.ventana_cliente = ListadoClientes()
            self.ventana_cliente.show()
            # Propagar el modo oscuro si está activado
            if self.modo_oscuro:
                self.ventana_cliente.toggle_modo.setChecked(True)
        elif archivo == "listado_productos.py":
            from ui.producto import ListadoProductos
            self.ventana_producto = ListadoProductos()
            self.ventana_producto.show()
            # Propagar el modo oscuro si está activado
            if self.modo_oscuro:
                self.ventana_producto.toggle_modo.setChecked(True)
        elif archivo == "listado_facturas.py":
            from ui.factura import ListadoFacturas
            self.ventana_factura = ListadoFacturas()
            self.ventana_factura.show()
            # Propagar el modo oscuro si está activado
            if self.modo_oscuro:
                self.ventana_factura.toggle_modo.setChecked(True)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = MenuPrincipal()
    ventana.show()
    sys.exit(app.exec_())
