import sys
from PyQt5.QtWidgets import (
    QApplication, QTableWidget, QTableWidgetItem, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QLineEdit, QMessageBox, QHeaderView, QCheckBox,
    QDialog, QFormLayout
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from ui.base import BaseWindow
from db.database import obtener_clientes, obtener_cliente_por_id, actualizar_cliente, eliminar_cliente, agregar_cliente

class ListadoClientes(BaseWindow):
    def __init__(self):
        super().__init__("LISTADO DE CLIENTES", (800, 600))
        self.titulo.setText("LISTADO DE CLIENTES")
        self.init_ui()
        self.finalizar_ui()
        self.cargar_clientes()
        
    def init_ui(self):
        # Añadir buscador
        busqueda_layout = QHBoxLayout()
        
        self.busqueda_input = QLineEdit()
        self.busqueda_input.setPlaceholderText("Buscar cliente...")
        self.busqueda_input.setStyleSheet(self.estilo_input())
        self.busqueda_input.textChanged.connect(self.filtrar_clientes)
        
        busqueda_layout.addWidget(QLabel("Buscar:"))
        busqueda_layout.addWidget(self.busqueda_input)
        
        # Añadir layout de búsqueda
        self.content_layout.addLayout(busqueda_layout)
        
        # Botón para agregar cliente
        btn_agregar = QPushButton("➕ AGREGAR CLIENTE")
        btn_agregar.setFont(QFont("Segoe UI", 10, QFont.Bold))
        btn_agregar.setCursor(Qt.PointingHandCursor)
        btn_agregar.setStyleSheet(self.estilo_boton())
        btn_agregar.clicked.connect(self.abrir_formulario_cliente)
        self.content_layout.addWidget(btn_agregar)
        
        # Tabla de clientes
        self.tabla = QTableWidget(0, 6)
        self.tabla.setHorizontalHeaderLabels(["ID", "Nombre", "RFC", "Email", "Editar", "Eliminar"])
        self.tabla.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.tabla.setStyleSheet("background-color: white; border-radius: 8px;")
        self.content_layout.addWidget(self.tabla)
        
        # Modo oscuro
        toggle_layout = QHBoxLayout()
        self.toggle_modo = QCheckBox(" MODO OSCURO")
        self.toggle_modo.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.toggle_modo.setStyleSheet("padding: 6px;")
        self.toggle_modo.stateChanged.connect(self.toggle_modo_oscuro)
        toggle_layout.addStretch()
        toggle_layout.addWidget(self.toggle_modo)
        
        self.content_layout.addLayout(toggle_layout)
        
    def cargar_clientes(self):
        try:
            clientes = obtener_clientes()
            self.tabla.setRowCount(len(clientes))
            
            for row, cliente in enumerate(clientes):
                self.tabla.setItem(row, 0, QTableWidgetItem(str(cliente[0])))
                self.tabla.setItem(row, 1, QTableWidgetItem(cliente[1]))
                self.tabla.setItem(row, 2, QTableWidgetItem(cliente[2]))
                self.tabla.setItem(row, 3, QTableWidgetItem(cliente[3] if cliente[3] else ""))
                
                # Añadir botón de editar
                btn_editar = QPushButton("✏️")
                btn_editar.setStyleSheet("""
                    QPushButton {
                        background-color: #4CAF50;
                        color: white;
                        border: none;
                        border-radius: 5px;
                        padding: 5px;
                    }
                    QPushButton:hover {
                        background-color: #45a049;
                    }
                """)
                btn_editar.clicked.connect(lambda _, c_id=cliente[0]: self.editar_cliente(c_id))
                self.tabla.setCellWidget(row, 4, btn_editar)
                
                # Añadir botón de eliminar
                btn_eliminar = QPushButton("🗑️")
                btn_eliminar.setStyleSheet("""
                    QPushButton {
                        background-color: #f44336;
                        color: white;
                        border: none;
                        border-radius: 5px;
                        padding: 5px;
                    }
                    QPushButton:hover {
                        background-color: #d32f2f;
                    }
                """)
                btn_eliminar.clicked.connect(lambda _, c_id=cliente[0]: self.eliminar_cliente(c_id))
                self.tabla.setCellWidget(row, 5, btn_eliminar)
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron cargar los clientes: {e}")
            
    def filtrar_clientes(self):
        texto = self.busqueda_input.text().lower()
        for row in range(self.tabla.rowCount()):
            mostrar = False
            for col in range(1, 4):  # Columnas: Nombre, RFC, Email
                item = self.tabla.item(row, col)
                if item and texto in item.text().lower():
                    mostrar = True
                    break
            self.tabla.setRowHidden(row, not mostrar)
            
    def abrir_formulario_cliente(self):
        self.form_cliente = ClienteForm()
        self.form_cliente.show()
        self.form_cliente.btn_volver.clicked.connect(self.cargar_clientes)
        
    def editar_cliente(self, cliente_id):
        # Obtener datos del cliente
        cliente = obtener_cliente_por_id(cliente_id)
        
        if not cliente:
            QMessageBox.warning(self, "Error", "No se pudo encontrar el cliente")
            return
        
        # Crear formulario de edición
        self.form_edicion = ClienteForm(modo_edicion=True, cliente_id=cliente_id)
        
        # Cargar datos actuales
        self.form_edicion.inputs[0].setText(cliente[1])  # Nombre
        self.form_edicion.inputs[1].setText(cliente[2])  # RFC
        self.form_edicion.inputs[2].setText(cliente[3] if cliente[3] else "")  # Dirección
        self.form_edicion.inputs[3].setText(cliente[4] if cliente[4] else "")  # Email
        
        # Mostrar formulario
        self.form_edicion.show()
        
        # Recargar la lista cuando se cierre el formulario
        self.form_edicion.btn_volver.clicked.connect(self.cargar_clientes)
        
    def eliminar_cliente(self, cliente_id):
        # Confirmar eliminación
        respuesta = QMessageBox.question(
            self, 
            "Confirmar eliminación",
            "¿Está seguro de que desea eliminar este cliente? Esta acción no se puede deshacer.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if respuesta == QMessageBox.Yes:
            try:
                eliminar_cliente(cliente_id)
                QMessageBox.information(self, "Éxito", "Cliente eliminado correctamente")
                self.cargar_clientes()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo eliminar el cliente: {e}")

class ClienteForm(BaseWindow):
    def __init__(self, modo_edicion=False, cliente_id=None):
        super().__init__("REGISTRO DE CLIENTE", (600, 500))
        self.titulo.setText("EDICIÓN DE CLIENTE" if modo_edicion else "REGISTRO DE CLIENTE")
        self.modo_edicion = modo_edicion
        self.cliente_id = cliente_id
        self.init_ui()
        self.finalizar_ui()
        
    def init_ui(self):
        # Formulario
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        
        # Campos del formulario
        labels = ["Nombre:", "RFC:", "Dirección:", "Email:"]
        self.inputs = []
        
        for label in labels:
            input_field = QLineEdit()
            input_field.setStyleSheet(self.estilo_input())
            input_field.setMinimumHeight(35)
            self.inputs.append(input_field)
            form_layout.addRow(label, input_field)
            
        self.content_layout.addLayout(form_layout)
        
        # Botón de guardar
        btn_guardar = QPushButton("💾 GUARDAR")
        btn_guardar.setFont(QFont("Segoe UI", 11, QFont.Bold))
        btn_guardar.setCursor(Qt.PointingHandCursor)
        btn_guardar.setStyleSheet(self.estilo_boton())
        btn_guardar.clicked.connect(self.guardar_cliente)
        self.content_layout.addWidget(btn_guardar)
        
        # Modo oscuro
        toggle_layout = QHBoxLayout()
        self.toggle_modo = QCheckBox(" MODO OSCURO")
        self.toggle_modo.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.toggle_modo.setStyleSheet("padding: 6px;")
        self.toggle_modo.stateChanged.connect(self.toggle_modo_oscuro)
        toggle_layout.addStretch()
        toggle_layout.addWidget(self.toggle_modo)
        
        self.content_layout.addLayout(toggle_layout)
        
    def validar_datos(self):
        errores = []
        
        if not self.inputs[0].text():
            errores.append("El nombre es obligatorio")
            
        if not self.inputs[1].text():
            errores.append("El RFC es obligatorio")
            
        return errores
        
    def guardar_cliente(self):
        nombre = self.inputs[0].text()
        rfc = self.inputs[1].text()
        direccion = self.inputs[2].text()
        email = self.inputs[3].text()

        # Validación
        errores = self.validar_datos()
        if errores:
            QMessageBox.warning(self, "Error", "\n".join(errores))
            return

        try:
            if self.modo_edicion:
                actualizar_cliente(self.cliente_id, nombre, rfc, direccion, email)
                QMessageBox.information(self, "Éxito", "Cliente actualizado correctamente")
            else:
                agregar_cliente(nombre, rfc, direccion, email)
                QMessageBox.information(self, "Éxito", "Cliente guardado correctamente")
                
            for input_field in self.inputs:
                input_field.clear()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo guardar: {e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = ListadoClientes()
    ventana.show()
    sys.exit(app.exec_())
