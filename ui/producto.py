import sys
from PyQt5.QtWidgets import (
    QApplication, QTableWidget, QTableWidgetItem, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QLineEdit, QMessageBox, QHeaderView, QCheckBox,
    QDialog, QFormLayout, QDoubleSpinBox
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from ui.base import BaseWindow
from db.database import (
    obtener_productos_con_descripcion, obtener_producto_por_id, 
    actualizar_producto, eliminar_producto, agregar_producto
)

class ListadoProductos(BaseWindow):
    def __init__(self):
        super().__init__("LISTADO DE PRODUCTOS", (800, 600))
        self.titulo.setText("LISTADO DE PRODUCTOS")
        self.init_ui()
        self.finalizar_ui()
        self.cargar_productos()
        
    def init_ui(self):
        # Añadir buscador
        busqueda_layout = QHBoxLayout()
        
        self.busqueda_input = QLineEdit()
        self.busqueda_input.setPlaceholderText("Buscar producto...")
        self.busqueda_input.setStyleSheet(self.estilo_input())
        self.busqueda_input.textChanged.connect(self.filtrar_productos)
        
        busqueda_layout.addWidget(QLabel("Buscar:"))
        busqueda_layout.addWidget(self.busqueda_input)
        
        # Añadir layout de búsqueda
        self.content_layout.addLayout(busqueda_layout)
        
        # Botón para agregar producto
        btn_agregar = QPushButton("➕ AGREGAR PRODUCTO")
        btn_agregar.setFont(QFont("Segoe UI", 10, QFont.Bold))
        btn_agregar.setCursor(Qt.PointingHandCursor)
        btn_agregar.setStyleSheet(self.estilo_boton())
        btn_agregar.clicked.connect(self.abrir_formulario_producto)
        self.content_layout.addWidget(btn_agregar)
        
        # Tabla de productos
        self.tabla = QTableWidget(0, 7)
        self.tabla.setHorizontalHeaderLabels(["ID", "Nombre", "Descripción", "Precio", "Unidad", "Editar", "Eliminar"])
        self.tabla.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.tabla.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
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
        
    def cargar_productos(self):
        try:
            productos = obtener_productos_con_descripcion()
            self.tabla.setRowCount(len(productos))
            
            for row, producto in enumerate(productos):
                self.tabla.setItem(row, 0, QTableWidgetItem(str(producto[0])))
                self.tabla.setItem(row, 1, QTableWidgetItem(producto[1]))
                self.tabla.setItem(row, 2, QTableWidgetItem(producto[2] if producto[2] else ""))
                self.tabla.setItem(row, 3, QTableWidgetItem(f"${producto[3]:.2f}"))
                self.tabla.setItem(row, 4, QTableWidgetItem(producto[4] if producto[4] else ""))
                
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
                btn_editar.clicked.connect(lambda _, p_id=producto[0]: self.editar_producto(p_id))
                self.tabla.setCellWidget(row, 5, btn_editar)
                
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
                btn_eliminar.clicked.connect(lambda _, p_id=producto[0]: self.eliminar_producto(p_id))
                self.tabla.setCellWidget(row, 6, btn_eliminar)
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron cargar los productos: {e}")
            
    def filtrar_productos(self):
        texto = self.busqueda_input.text().lower()
        for row in range(self.tabla.rowCount()):
            mostrar = False
            for col in range(1, 5):  # Columnas: Nombre, Descripción, Precio, Unidad
                item = self.tabla.item(row, col)
                if item and texto in item.text().lower():
                    mostrar = True
                    break
            self.tabla.setRowHidden(row, not mostrar)
            
    def abrir_formulario_producto(self):
        self.form_producto = ProductoForm()
        self.form_producto.show()
        self.form_producto.btn_volver.clicked.connect(self.cargar_productos)
        
    def editar_producto(self, producto_id):
        # Obtener datos del producto
        producto = obtener_producto_por_id(producto_id)
        
        if not producto:
            QMessageBox.warning(self, "Error", "No se pudo encontrar el producto")
            return
        
        # Crear formulario de edición
        self.form_edicion = ProductoForm(modo_edicion=True, producto_id=producto_id)
        
        # Cargar datos actuales
        self.form_edicion.inputs[0].setText(producto[1])  # Nombre
        self.form_edicion.inputs[1].setText(producto[2] if producto[2] else "")  # Descripción
        self.form_edicion.inputs[2].setValue(producto[3])  # Precio
        self.form_edicion.inputs[3].setText(producto[4] if producto[4] else "")  # Unidad
        self.form_edicion.inputs[4].setText(producto[5] if producto[5] else "")  # Clave SAT
        
        # Mostrar formulario
        self.form_edicion.show()
        
        # Recargar la lista cuando se cierre el formulario
        self.form_edicion.btn_volver.clicked.connect(self.cargar_productos)
        
    def eliminar_producto(self, producto_id):
        # Confirmar eliminación
        respuesta = QMessageBox.question(
            self, 
            "Confirmar eliminación",
            "¿Está seguro de que desea eliminar este producto? Esta acción no se puede deshacer.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if respuesta == QMessageBox.Yes:
            try:
                eliminar_producto(producto_id)
                QMessageBox.information(self, "Éxito", "Producto eliminado correctamente")
                self.cargar_productos()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo eliminar el producto: {e}")

class ProductoForm(BaseWindow):
    def __init__(self, modo_edicion=False, producto_id=None):
        super().__init__("REGISTRO DE PRODUCTO", (600, 550))
        self.titulo.setText("EDICIÓN DE PRODUCTO" if modo_edicion else "REGISTRO DE PRODUCTO")
        self.modo_edicion = modo_edicion
        self.producto_id = producto_id
        self.init_ui()
        self.finalizar_ui()
        
    def init_ui(self):
        # Formulario
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        
        # Campos del formulario
        labels = ["Nombre:", "Descripción:", "Precio:", "Unidad:", "Clave SAT:"]
        self.inputs = []
        
        for i, label in enumerate(labels):
            if i == 2:  # Campo de precio
                input_field = QDoubleSpinBox()
                input_field.setRange(0, 1000000)
                input_field.setDecimals(2)
                input_field.setSingleStep(1)
                input_field.setPrefix("$ ")
            else:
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
        btn_guardar.clicked.connect(self.guardar_producto)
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
            
        if self.inputs[2].value() <= 0:
            errores.append("El precio debe ser mayor a cero")
            
        return errores
        
    def guardar_producto(self):
        nombre = self.inputs[0].text()
        descripcion = self.inputs[1].text()
        precio = self.inputs[2].value()
        unidad = self.inputs[3].text()
        clave_sat = self.inputs[4].text()

        # Validación
        errores = self.validar_datos()
        if errores:
            QMessageBox.warning(self, "Error", "\n".join(errores))
            return

        try:
            if self.modo_edicion:
                actualizar_producto(self.producto_id, nombre, descripcion, precio, unidad, clave_sat)
                QMessageBox.information(self, "Éxito", "Producto actualizado correctamente")
            else:
                agregar_producto(nombre, descripcion, precio, unidad, clave_sat)
                QMessageBox.information(self, "Éxito", "Producto guardado correctamente")
                
            self.inputs[0].clear()
            self.inputs[1].clear()
            self.inputs[2].setValue(0.00)
            self.inputs[3].clear()
            self.inputs[4].clear()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo guardar: {e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = ListadoProductos()
    ventana.show()
    sys.exit(app.exec_())
