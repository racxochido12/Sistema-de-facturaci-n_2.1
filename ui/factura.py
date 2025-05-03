from PyQt5.QtWidgets import (
    QApplication, QTableWidget, QTableWidgetItem, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QLineEdit, QMessageBox, QHeaderView, QCheckBox,
    QDialog, QFormLayout, QDoubleSpinBox, QSpinBox, QComboBox, QTextBrowser,
    QFileDialog, QTextEdit, QWidget  # <-- ¡AQUÍ ESTÁ LA CORRECCIÓN!
)

from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from ui.base import BaseWindow
from db.database import (
    obtener_facturas_con_productos, obtener_factura_detalle, obtener_clientes,
    obtener_productos, guardar_factura, actualizar_factura, eliminar_factura
)
from utils.pdf_generator import generar_pdf_factura
from utils.xml_generator import generar_xml_factura
from utils.email_sender import enviar_email
import os
import tempfile

class ListadoFacturas(BaseWindow):
    def __init__(self):
        super().__init__("LISTADO DE FACTURAS", (1000, 600))
        self.titulo.setText("LISTADO DE FACTURAS")
        self.init_ui()
        self.finalizar_ui()
        self.cargar_facturas()
        
    def init_ui(self):
        # Añadir buscador
        busqueda_layout = QHBoxLayout()
        
        self.busqueda_input = QLineEdit()
        self.busqueda_input.setPlaceholderText("Buscar factura...")
        self.busqueda_input.setStyleSheet(self.estilo_input())
        self.busqueda_input.textChanged.connect(self.filtrar_facturas)
        
        busqueda_layout.addWidget(QLabel("Buscar:"))
        busqueda_layout.addWidget(self.busqueda_input)
        
        # Añadir layout de búsqueda
        self.content_layout.addLayout(busqueda_layout)
        
        # Botón para crear factura
        btn_crear = QPushButton("➕ CREAR FACTURA")
        btn_crear.setFont(QFont("Segoe UI", 10, QFont.Bold))
        btn_crear.setCursor(Qt.PointingHandCursor)
        btn_crear.setStyleSheet(self.estilo_boton())
        btn_crear.clicked.connect(self.abrir_crear_factura)
        self.content_layout.addWidget(btn_crear)
        
        # Tabla de facturas
        self.tabla = QTableWidget(0, 8)
        self.tabla.setHorizontalHeaderLabels([
            "ID", "Cliente", "Fecha", "Productos", "Total", "PDF", "XML", "Acciones"
        ])
        self.tabla.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.tabla.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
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
        
    def cargar_facturas(self):
        try:
            facturas = obtener_facturas_con_productos()
            self.tabla.setRowCount(len(facturas))
            
            for row, factura in enumerate(facturas):
                self.tabla.setItem(row, 0, QTableWidgetItem(str(factura['id'])))
                self.tabla.setItem(row, 1, QTableWidgetItem(factura['cliente']))
                self.tabla.setItem(row, 2, QTableWidgetItem(factura['fecha']))
                self.tabla.setItem(row, 3, QTableWidgetItem(factura['productos']))
                self.tabla.setItem(row, 4, QTableWidgetItem(f"${factura['total']:.2f}"))
                
                # Botón para generar PDF
                btn_pdf = QPushButton("📄 PDF")
                btn_pdf.setStyleSheet("""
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
                btn_pdf.clicked.connect(lambda _, fid=factura['id']: self.exportar_pdf(fid))
                self.tabla.setCellWidget(row, 5, btn_pdf)
                
                # Botón para generar XML
                btn_xml = QPushButton("📊 XML")
                btn_xml.setStyleSheet("""
                    QPushButton {
                        background-color: #2196F3;
                        color: white;
                        border: none;
                        border-radius: 5px;
                        padding: 5px;
                    }
                    QPushButton:hover {
                        background-color: #0b7dda;
                    }
                """)
                btn_xml.clicked.connect(lambda _, fid=factura['id']: self.exportar_xml(fid))
                self.tabla.setCellWidget(row, 6, btn_xml)
                
                # Botones de acciones (menú desplegable)
                acciones_widget = QWidget()
                acciones_layout = QHBoxLayout(acciones_widget)
                acciones_layout.setContentsMargins(0, 0, 0, 0)
                
                # Botón de vista previa
                btn_vista = QPushButton("👁️")
                btn_vista.setToolTip("Vista previa")
                btn_vista.setStyleSheet("""
                    QPushButton {
                        background-color: #9c27b0;
                        color: white;
                        border: none;
                        border-radius: 5px;
                        padding: 5px;
                    }
                    QPushButton:hover {
                        background-color: #7b1fa2;
                    }
                """)
                btn_vista.clicked.connect(lambda _, fid=factura['id']: self.vista_previa_factura(fid))
                
                # Botón de editar
                btn_editar = QPushButton("✏️")
                btn_editar.setToolTip("Editar factura")
                btn_editar.setStyleSheet("""
                    QPushButton {
                        background-color: #ff9800;
                        color: white;
                        border: none;
                        border-radius: 5px;
                        padding: 5px;
                    }
                    QPushButton:hover {
                        background-color: #e68a00;
                    }
                """)
                btn_editar.clicked.connect(lambda _, fid=factura['id']: self.editar_factura(fid))
                
                # Botón de enviar por correo
                btn_email = QPushButton("📧")
                btn_email.setToolTip("Enviar por correo")
                btn_email.setStyleSheet("""
                    QPushButton {
                        background-color: #00bcd4;
                        color: white;
                        border: none;
                        border-radius: 5px;
                        padding: 5px;
                    }
                    QPushButton:hover {
                        background-color: #008ba3;
                    }
                """)
                btn_email.clicked.connect(lambda _, fid=factura['id']: self.enviar_factura_email(fid))
                
                # Botón de eliminar
                btn_eliminar = QPushButton("🗑️")
                btn_eliminar.setToolTip("Eliminar factura")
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
                btn_eliminar.clicked.connect(lambda _, fid=factura['id']: self.eliminar_factura(fid))
                
                acciones_layout.addWidget(btn_vista)
                acciones_layout.addWidget(btn_editar)
                acciones_layout.addWidget(btn_email)
                acciones_layout.addWidget(btn_eliminar)
                
                self.tabla.setCellWidget(row, 7, acciones_widget)
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron cargar las facturas: {e}")
            
    def filtrar_facturas(self):
        texto = self.busqueda_input.text().lower()
        for row in range(self.tabla.rowCount()):
            mostrar = False
            for col in range(1, 4):  # Columnas: Cliente, Fecha, Productos
                item = self.tabla.item(row, col)
                if item and texto in item.text().lower():
                    mostrar = True
                    break
            self.tabla.setRowHidden(row, not mostrar)
            
    def abrir_crear_factura(self):
        self.form_factura = CrearFactura()
        self.form_factura.show()
        self.form_factura.btn_volver.clicked.connect(self.cargar_facturas)
        
    def exportar_pdf(self, factura_id):
        try:
            # Abrir diálogo para seleccionar ubicación
            ruta_guardado, _ = QFileDialog.getSaveFileName(
                self,
                "Guardar PDF",
                f"factura_{factura_id}.pdf",
                "Archivos PDF (*.pdf)"
            )
            
            if not ruta_guardado:
                return  # Usuario canceló
                
            # Generar PDF en la ubicación seleccionada
            ruta_pdf = generar_pdf_factura(factura_id, ruta_guardado)
            
            QMessageBox.information(
                self, 
                "PDF Generado", 
                f"Se ha generado el PDF de la factura #{factura_id} en {ruta_pdf}"
            )
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo generar el PDF: {e}")

    def exportar_xml(self, factura_id):
        try:
            # Abrir diálogo para seleccionar ubicación
            ruta_guardado, _ = QFileDialog.getSaveFileName(
                self,
                "Guardar XML",
                f"factura_{factura_id}.xml",
                "Archivos XML (*.xml)"
            )
            
            if not ruta_guardado:
                return  # Usuario canceló
                
            # Generar XML en la ubicación seleccionada
            ruta_xml = generar_xml_factura(factura_id, ruta_guardado)
            
            QMessageBox.information(
                self, 
                "XML Generado", 
                f"Se ha generado el XML de la factura #{factura_id} en {ruta_xml}"
            )
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo generar el XML: {e}")
            
    def vista_previa_factura(self, factura_id):
        try:
            datos = obtener_factura_detalle(factura_id)
            if not datos:
                QMessageBox.warning(self, "Error", "No se encontró la factura")
                return
                
            # Crear diálogo de vista previa
            dialogo = QDialog(self)
            dialogo.setWindowTitle(f"Vista Previa - Factura #{factura_id}")
            dialogo.setMinimumSize(600, 400)
            
            layout = QVBoxLayout(dialogo)
            
            # Crear contenido HTML para la vista previa
            factura = datos['factura']
            detalles = datos['detalles']
            
            html_content = f"""
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 20px; }}
                    h1 {{ color: #0D47A1; text-align: center; }}
                    .info {{ margin-bottom: 20px; }}
                    table {{ width: 100%; border-collapse: collapse; }}
                    th {{ background-color: #0D47A1; color: white; padding: 8px; text-align: left; }}
                    td {{ padding: 8px; border-bottom: 1px solid #ddd; }}
                    .total {{ font-weight: bold; text-align: right; }}
                </style>
            </head>
            <body>
                <h1>FACTURA #{factura[0]}</h1>
                
                <div class="info">
                    <p><strong>Fecha:</strong> {factura[1]}</p>
                    <p><strong>Cliente:</strong> {factura[2]}</p>
                    <p><strong>RFC:</strong> {factura[3]}</p>
                    <p><strong>Dirección:</strong> {factura[4] or ""}</p>
                </div>
                
                <table>
                    <tr>
                        <th>Producto</th>
                        <th>Cantidad</th>
                        <th>Precio Unit.</th>
                        <th>Subtotal</th>
                    </tr>
            """
            
            for detalle in detalles:
                html_content += f"""
                    <tr>
                        <td>{detalle[1]}</td>
                        <td>{detalle[2]}</td>
                        <td>${detalle[3]:.2f}</td>
                        <td>${detalle[4]:.2f}</td>
                    </tr>
                """
                
            html_content += f"""
                </table>
                
                <div class="total">
                    <p>Subtotal: ${factura[5]:.2f}</p>
                    <p>IVA: ${factura[6]:.2f}</p>
                    <p>Total: ${factura[7]:.2f}</p>
                </div>
            </body>
            </html>
            """
            
            # Mostrar contenido en un navegador de texto
            browser = QTextBrowser()
            browser.setHtml(html_content)
            layout.addWidget(browser)
            
            dialogo.setLayout(layout)
            dialogo.exec_()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo mostrar la vista previa: {e}")
            
    def editar_factura(self, factura_id):
        try:
            datos = obtener_factura_detalle(factura_id)
            
            if not datos:
                QMessageBox.warning(self, "Error", "No se encontró la factura")
                return
                
            # Crear formulario de edición
            self.form_edicion = EditarFactura(factura_id)
            self.form_edicion.show()
            
            # Recargar la lista cuando se cierre el formulario
            self.form_edicion.btn_volver.clicked.connect(self.cargar_facturas)
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo abrir el editor de facturas: {e}")
            
    def enviar_factura_email(self, factura_id):
        try:
            datos = obtener_factura_detalle(factura_id)
            if not datos:
                QMessageBox.warning(self, "Error", "No se encontró la factura")
                return
                
            # Obtener email del cliente
            cliente_email = ""
            for i in range(len(datos['factura'])):
                if i == 4:  # Índice del email en la consulta
                    cliente_email = datos['factura'][i] if datos['factura'][i] else ""
            
            # Crear diálogo para envío de correo
            dialogo = QDialog(self)
            dialogo.setWindowTitle(f"Enviar Factura #{factura_id} por Correo")
            dialogo.setMinimumSize(500, 400)
            
            layout = QVBoxLayout(dialogo)
            
            # Campos del formulario
            layout.addWidget(QLabel("Para:"))
            email_input = QLineEdit()
            if cliente_email:
                email_input.setText(cliente_email)
            layout.addWidget(email_input)
            
            layout.addWidget(QLabel("Asunto:"))
            asunto_input = QLineEdit(f"Factura #{factura_id}")
            layout.addWidget(asunto_input)
            
            layout.addWidget(QLabel("Mensaje:"))
            mensaje_input = QTextEdit()
            mensaje_input.setText(f"""Estimado cliente,

Adjunto encontrará la factura #{factura_id} con fecha {datos['factura'][1]}.

Gracias por su preferencia.

Saludos cordiales,
Sistema de Facturación
""")
            layout.addWidget(mensaje_input)
            
            # Opciones de adjuntos
            adjuntos_layout = QHBoxLayout()
            adjuntar_pdf = QCheckBox("Adjuntar PDF")
            adjuntar_pdf.setChecked(True)
            adjuntar_xml = QCheckBox("Adjuntar XML")
            adjuntar_xml.setChecked(True)
            adjuntos_layout.addWidget(adjuntar_pdf)
            adjuntos_layout.addWidget(adjuntar_xml)
            layout.addLayout(adjuntos_layout)
            
            # Botones
            botones_layout = QHBoxLayout()
            btn_cancelar = QPushButton("Cancelar")
            btn_cancelar.clicked.connect(dialogo.reject)
            btn_enviar = QPushButton("Enviar")
            btn_enviar.setStyleSheet("background-color: #4CAF50; color: white;")
            
            def enviar_email_factura():
                try:
                    destinatario = email_input.text()
                    asunto = asunto_input.text()
                    mensaje = mensaje_input.toPlainText()
                    
                    if not destinatario or '@' not in destinatario:
                        QMessageBox.warning(dialogo, "Error", "Debe ingresar un email válido")
                        return
                        
                    adjuntos = []
                    
                    # Generar adjuntos temporales
                    temp_dir = tempfile.gettempdir()
                    
                    if adjuntar_pdf.isChecked():
                        pdf_temp = os.path.join(temp_dir, f"factura_{factura_id}.pdf")
                        generar_pdf_factura(factura_id, pdf_temp)
                        adjuntos.append(pdf_temp)
                        
                    if adjuntar_xml.isChecked():
                        xml_temp = os.path.join(temp_dir, f"factura_{factura_id}.xml")
                        generar_xml_factura(factura_id, xml_temp)
                        adjuntos.append(xml_temp)
                    
                    # Enviar correo
                    enviar_email(destinatario, asunto, mensaje, adjuntos, dialogo)
                    
                    QMessageBox.information(dialogo, "Éxito", "Correo enviado correctamente")
                    dialogo.accept()
                    
                except Exception as e:
                    QMessageBox.critical(dialogo, "Error", f"No se pudo enviar el correo: {e}")
            
            btn_enviar.clicked.connect(enviar_email_factura)
            
            botones_layout.addWidget(btn_cancelar)
            botones_layout.addWidget(btn_enviar)
            layout.addLayout(botones_layout)
            
            dialogo.setLayout(layout)
            dialogo.exec_()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo preparar el envío de correo: {e}")
            
    def eliminar_factura(self, factura_id):
        # Confirmar eliminación
        respuesta = QMessageBox.question(
            self, 
            "Confirmar eliminación",
            "¿Está seguro de que desea eliminar esta factura? Esta acción no se puede deshacer.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if respuesta == QMessageBox.Yes:
            try:
                eliminar_factura(factura_id)
                QMessageBox.information(self, "Éxito", "Factura eliminada correctamente")
                self.cargar_facturas()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo eliminar la factura: {e}")

class CrearFactura(BaseWindow):
    def __init__(self):
        super().__init__("CREAR FACTURA", (800, 600))
        self.titulo.setText("CREAR FACTURA")
        self.init_ui()
        self.finalizar_ui()
        
    def init_ui(self):
        # Sección de cliente
        cliente_layout = QHBoxLayout()
        
        cliente_label = QLabel("Cliente:")
        cliente_label.setFont(QFont("Segoe UI", 10, QFont.Bold))
        cliente_label.setStyleSheet("color: #0D47A1;")
        
        self.cliente_combo = QComboBox()
        self.cliente_combo.setStyleSheet(self.estilo_input())
        self.cliente_combo.setMinimumHeight(35)
        
        # Cargar clientes
        try:
            self.clientes = obtener_clientes()
            for cliente in self.clientes:
                self.cliente_combo.addItem(f"{cliente[1]}", cliente[0])
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron cargar los clientes: {e}")
            
        cliente_layout.addWidget(cliente_label, 1)
        cliente_layout.addWidget(self.cliente_combo, 3)
        
        self.content_layout.addLayout(cliente_layout)
        
        # Sección de agregar producto
        producto_layout = QHBoxLayout()
        
        producto_label = QLabel("Producto:")
        producto_label.setFont(QFont("Segoe UI", 10, QFont.Bold))
        producto_label.setStyleSheet("color: #0D47A1;")
        
        self.producto_combo = QComboBox()
        self.producto_combo.setStyleSheet(self.estilo_input())
        self.producto_combo.setMinimumHeight(35)
        
        cantidad_label = QLabel("Cantidad:")
        cantidad_label.setFont(QFont("Segoe UI", 10, QFont.Bold))
        cantidad_label.setStyleSheet("color: #0D47A1;")
        
        self.cantidad_spin = QSpinBox()
        self.cantidad_spin.setStyleSheet(self.estilo_input())
        self.cantidad_spin.setMinimumHeight(35)
        self.cantidad_spin.setMinimum(1)
        self.cantidad_spin.setMaximum(1000)
        
        agregar_btn = QPushButton("➕ AGREGAR")
        agregar_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        agregar_btn.setCursor(Qt.PointingHandCursor)
        agregar_btn.setStyleSheet(self.estilo_boton())
        agregar_btn.clicked.connect(self.agregar_producto_a_tabla)
        
        # Cargar productos
        try:
            self.productos = obtener_productos()
            for producto in self.productos:
                self.producto_combo.addItem(f"{producto[1]} - ${producto[2]:.2f}", producto[0])
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron cargar los productos: {e}")
            
        producto_layout.addWidget(producto_label, 1)
        producto_layout.addWidget(self.producto_combo, 3)
        producto_layout.addWidget(cantidad_label, 1)
        producto_layout.addWidget(self.cantidad_spin, 1)
        producto_layout.addWidget(agregar_btn, 1)
        
        self.content_layout.addLayout(producto_layout)
        
        # Tabla de productos seleccionados
        self.tabla = QTableWidget(0, 6)
        self.tabla.setHorizontalHeaderLabels(["ID", "Producto", "Precio Unit.", "Cantidad", "Subtotal", "Eliminar"])
        self.tabla.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.tabla.setStyleSheet("background-color: white; border-radius: 8px;")
        
        self.content_layout.addWidget(QLabel("Productos seleccionados:"))
        self.content_layout.addWidget(self.tabla)
        
        # Sección de totales
        totales_layout = QHBoxLayout()
        
        iva_label = QLabel("IVA (%):")
        iva_label.setFont(QFont("Segoe UI", 10, QFont.Bold))
        iva_label.setStyleSheet("color: #0D47A1;")
        
        self.iva_spin = QDoubleSpinBox()
        self.iva_spin.setStyleSheet(self.estilo_input())
        self.iva_spin.setMinimumHeight(35)
        self.iva_spin.setMinimum(0)
        self.iva_spin.setMaximum(25)
        self.iva_spin.setValue(16)
        self.iva_spin.valueChanged.connect(self.actualizar_totales)
        
        self.subtotal_label = QLabel("Subtotal: $0.00")
        self.subtotal_label.setFont(QFont("Segoe UI", 10))
        
        self.iva_monto_label = QLabel("IVA: $0.00")
        self.iva_monto_label.setFont(QFont("Segoe UI", 10))
        
        self.total_label = QLabel("TOTAL: $0.00")
        self.total_label.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.total_label.setStyleSheet("color: #0D47A1;")
        
        totales_layout.addWidget(iva_label)
        totales_layout.addWidget(self.iva_spin)
        totales_layout.addWidget(self.subtotal_label)
        totales_layout.addWidget(self.iva_monto_label)
        totales_layout.addWidget(self.total_label)
        
        self.content_layout.addLayout(totales_layout)
        
        # Botón de guardar factura
        guardar_btn = QPushButton("💾 GUARDAR FACTURA")
        guardar_btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
        guardar_btn.setCursor(Qt.PointingHandCursor)
        guardar_btn.setStyleSheet(self.estilo_boton())
        guardar_btn.clicked.connect(self.guardar_factura)
        
        self.content_layout.addWidget(guardar_btn)
        
        # Modo oscuro
        toggle_layout = QHBoxLayout()
        self.toggle_modo = QCheckBox(" MODO OSCURO")
        self.toggle_modo.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.toggle_modo.setStyleSheet("padding: 6px;")
        self.toggle_modo.stateChanged.connect(self.toggle_modo_oscuro)
        toggle_layout.addStretch()
        toggle_layout.addWidget(self.toggle_modo)
        
        self.content_layout.addLayout(toggle_layout)
        
    def agregar_producto_a_tabla(self):
        producto_idx = self.producto_combo.currentIndex()
        if producto_idx < 0:
            return
            
        producto_id = self.productos[producto_idx][0]
        producto_nombre = self.productos[producto_idx][1]
        producto_precio = self.productos[producto_idx][2]
        cantidad = self.cantidad_spin.value()
        
        if cantidad <= 0:
            QMessageBox.warning(self, "Error", "La cantidad debe ser mayor a cero")
            return
            
        subtotal = producto_precio * cantidad
        
        # Verificar si el producto ya está en la tabla
        for row in range(self.tabla.rowCount()):
            if int(self.tabla.item(row, 0).text()) == producto_id:
                # Actualizar cantidad
                nueva_cantidad = int(self.tabla.item(row, 3).text()) + cantidad
                nuevo_subtotal = producto_precio * nueva_cantidad
                self.tabla.item(row, 3).setText(str(nueva_cantidad))
                self.tabla.item(row, 4).setText(f"{nuevo_subtotal:.2f}")
                self.actualizar_totales()
                return
        
        # Agregar nuevo producto
        row = self.tabla.rowCount()
        self.tabla.insertRow(row)
        
        self.tabla.setItem(row, 0, QTableWidgetItem(str(producto_id)))
        self.tabla.setItem(row, 1, QTableWidgetItem(producto_nombre))
        self.tabla.setItem(row, 2, QTableWidgetItem(f"{producto_precio:.2f}"))
        self.tabla.setItem(row, 3, QTableWidgetItem(str(cantidad)))
        self.tabla.setItem(row, 4, QTableWidgetItem(f"{subtotal:.2f}"))
        
        # Botón para eliminar fila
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
        btn_eliminar.clicked.connect(lambda _, r=row: self.eliminar_fila(r))
        self.tabla.setCellWidget(row, 5, btn_eliminar)
        
        self.actualizar_totales()
        
    def eliminar_fila(self, row):
        self.tabla.removeRow(row)
        self.actualizar_totales()
        
    def actualizar_totales(self):
        subtotal = 0
        for row in range(self.tabla.rowCount()):
            subtotal += float(self.tabla.item(row, 4).text())
            
        iva_porcentaje = self.iva_spin.value()
        iva_monto = subtotal * (iva_porcentaje / 100)
        total = subtotal + iva_monto
        
        self.subtotal_label.setText(f"Subtotal: ${subtotal:.2f}")
        self.iva_monto_label.setText(f"IVA: ${iva_monto:.2f}")
        self.total_label.setText(f"TOTAL: ${total:.2f}")
        
    def guardar_factura(self):
        if self.tabla.rowCount() == 0:
            QMessageBox.warning(self, "Error", "Debe agregar al menos un producto")
            return
            
        cliente_id = self.cliente_combo.currentData()
        iva_porcentaje = self.iva_spin.value()
        
        items = []
        for row in range(self.tabla.rowCount()):
            producto_id = int(self.tabla.item(row, 0).text())
            precio = float(self.tabla.item(row, 2).text())
            cantidad = int(self.tabla.item(row, 3).text())
            
            items.append({
                'id': producto_id,
                'precio': precio,
                'cantidad': cantidad
            })
            
        try:
            factura_id = guardar_factura(cliente_id, items, iva_porcentaje)
            QMessageBox.information(self, "Éxito", f"Factura #{factura_id} guardada correctamente")
            
            # Preguntar si desea generar PDF
            respuesta = QMessageBox.question(
                self, 
                "Generar PDF",
                "¿Desea generar el PDF de la factura?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.Yes
            )
            
            if respuesta == QMessageBox.Yes:
                # Abrir diálogo para seleccionar ubicación
                ruta_guardado, _ = QFileDialog.getSaveFileName(
                    self,
                    "Guardar PDF",
                    f"factura_{factura_id}.pdf",
                    "Archivos PDF (*.pdf)"
                )
                
                if ruta_guardado:
                    # Generar PDF en la ubicación seleccionada
                    ruta_pdf = generar_pdf_factura(factura_id, ruta_guardado)
                    
                    QMessageBox.information(
                        self, 
                        "PDF Generado", 
                        f"Se ha generado el PDF de la factura #{factura_id} en {ruta_pdf}"
                    )
            
            # Limpiar tabla
            self.tabla.setRowCount(0)
            self.actualizar_totales()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo guardar la factura: {e}")

class EditarFactura(BaseWindow):
    def __init__(self, factura_id):
        super().__init__(f"EDITAR FACTURA #{factura_id}", (800, 600))
        self.titulo.setText(f"EDITAR FACTURA #{factura_id}")
        self.factura_id = factura_id
        self.init_ui()
        self.finalizar_ui()
        self.cargar_datos_factura()
        
    def init_ui(self):
        # Similar a CrearFactura pero con datos precargados
        # Sección de cliente
        cliente_layout = QHBoxLayout()
        
        cliente_label = QLabel("Cliente:")
        cliente_label.setFont(QFont("Segoe UI", 10, QFont.Bold))
        cliente_label.setStyleSheet("color: #0D47A1;")
        
        self.cliente_combo = QComboBox()
        self.cliente_combo.setStyleSheet(self.estilo_input())
        self.cliente_combo.setMinimumHeight(35)
        
        # Cargar clientes
        try:
            self.clientes = obtener_clientes()
            for cliente in self.clientes:
                self.cliente_combo.addItem(f"{cliente[1]}", cliente[0])
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron cargar los clientes: {e}")
            
        cliente_layout.addWidget(cliente_label, 1)
        cliente_layout.addWidget(self.cliente_combo, 3)
        
        self.content_layout.addLayout(cliente_layout)
        
        # Sección de agregar producto
        producto_layout = QHBoxLayout()
        
        producto_label = QLabel("Producto:")
        producto_label.setFont(QFont("Segoe UI", 10, QFont.Bold))
        producto_label.setStyleSheet("color: #0D47A1;")
        
        self.producto_combo = QComboBox()
        self.producto_combo.setStyleSheet(self.estilo_input())
        self.producto_combo.setMinimumHeight(35)
        
        cantidad_label = QLabel("Cantidad:")
        cantidad_label.setFont(QFont("Segoe UI", 10, QFont.Bold))
        cantidad_label.setStyleSheet("color: #0D47A1;")
        
        self.cantidad_spin = QSpinBox()
        self.cantidad_spin.setStyleSheet(self.estilo_input())
        self.cantidad_spin.setMinimumHeight(35)
        self.cantidad_spin.setMinimum(1)
        self.cantidad_spin.setMaximum(1000)
        
        agregar_btn = QPushButton("➕ AGREGAR")
        agregar_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        agregar_btn.setCursor(Qt.PointingHandCursor)
        agregar_btn.setStyleSheet(self.estilo_boton())
        agregar_btn.clicked.connect(self.agregar_producto_a_tabla)
        
        # Cargar productos
        try:
            self.productos = obtener_productos()
            for producto in self.productos:
                self.producto_combo.addItem(f"{producto[1]} - ${producto[2]:.2f}", producto[0])
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron cargar los productos: {e}")
            
        producto_layout.addWidget(producto_label, 1)
        producto_layout.addWidget(self.producto_combo, 3)
        producto_layout.addWidget(cantidad_label, 1)
        producto_layout.addWidget(self.cantidad_spin, 1)
        producto_layout.addWidget(agregar_btn, 1)
        
        self.content_layout.addLayout(producto_layout)
        
        # Tabla de productos seleccionados
        self.tabla = QTableWidget(0, 6)
        self.tabla.setHorizontalHeaderLabels(["ID", "Producto", "Precio Unit.", "Cantidad", "Subtotal", "Eliminar"])
        self.tabla.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.tabla.setStyleSheet("background-color: white; border-radius: 8px;")
        
        self.content_layout.addWidget(QLabel("Productos seleccionados:"))
        self.content_layout.addWidget(self.tabla)
        
        # Sección de totales
        totales_layout = QHBoxLayout()
        
        iva_label = QLabel("IVA (%):")
        iva_label.setFont(QFont("Segoe UI", 10, QFont.Bold))
        iva_label.setStyleSheet("color: #0D47A1;")
        
        self.iva_spin = QDoubleSpinBox()
        self.iva_spin.setStyleSheet(self.estilo_input())
        self.iva_spin.setMinimumHeight(35)
        self.iva_spin.setMinimum(0)
        self.iva_spin.setMaximum(25)
        self.iva_spin.setValue(16)
        self.iva_spin.valueChanged.connect(self.actualizar_totales)
        
        self.subtotal_label = QLabel("Subtotal: $0.00")
        self.subtotal_label.setFont(QFont("Segoe UI", 10))
        
        self.iva_monto_label = QLabel("IVA: $0.00")
        self.iva_monto_label.setFont(QFont("Segoe UI", 10))
        
        self.total_label = QLabel("TOTAL: $0.00")
        self.total_label.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.total_label.setStyleSheet("color: #0D47A1;")
        
        totales_layout.addWidget(iva_label)
        totales_layout.addWidget(self.iva_spin)
        totales_layout.addWidget(self.subtotal_label)
        totales_layout.addWidget(self.iva_monto_label)
        totales_layout.addWidget(self.total_label)
        
        self.content_layout.addLayout(totales_layout)
        
        # Botón de guardar factura
        guardar_btn = QPushButton("💾 GUARDAR CAMBIOS")
        guardar_btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
        guardar_btn.setCursor(Qt.PointingHandCursor)
        guardar_btn.setStyleSheet(self.estilo_boton())
        guardar_btn.clicked.connect(self.guardar_cambios)
        
        self.content_layout.addWidget(guardar_btn)
        
        # Modo oscuro
        toggle_layout = QHBoxLayout()
        self.toggle_modo = QCheckBox(" MODO OSCURO")
        self.toggle_modo.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.toggle_modo.setStyleSheet("padding: 6px;")
        self.toggle_modo.stateChanged.connect(self.toggle_modo_oscuro)
        toggle_layout.addStretch()
        toggle_layout.addWidget(self.toggle_modo)
        
        self.content_layout.addLayout(toggle_layout)
        
    def cargar_datos_factura(self):
        try:
            datos = obtener_factura_detalle(self.factura_id)
            if not datos:
                QMessageBox.warning(self, "Error", "No se encontró la factura")
                self.close()
                return
                
            factura = datos['factura']
            detalles = datos['detalles']
            
            # Seleccionar cliente
            cliente_id = factura[8]  # Índice del cliente_id en la consulta
            for i in range(self.cliente_combo.count()):
                if self.cliente_combo.itemData(i) == cliente_id:
                    self.cliente_combo.setCurrentIndex(i)
                    break
                    
            # Cargar productos
            for detalle in detalles:
                producto_id = detalle[0]  # Índice del producto_id en la consulta
                nombre = detalle[1]
                cantidad = detalle[2]
                precio = detalle[3]
                subtotal = detalle[4]
                
                row = self.tabla.rowCount()
                self.tabla.insertRow(row)
                
                self.tabla.setItem(row, 0, QTableWidgetItem(str(producto_id)))
                self.tabla.setItem(row, 1, QTableWidgetItem(nombre))
                self.tabla.setItem(row, 2, QTableWidgetItem(f"{precio:.2f}"))
                self.tabla.setItem(row, 3, QTableWidgetItem(str(cantidad)))
                self.tabla.setItem(row, 4, QTableWidgetItem(f"{subtotal:.2f}"))
                
                # Botón para eliminar fila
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
                btn_eliminar.clicked.connect(lambda _, r=row: self.eliminar_fila(r))
                self.tabla.setCellWidget(row, 5, btn_eliminar)
                
            # Configurar IVA
            iva_porcentaje = (factura[6] / factura[5]) * 100 if factura[5] > 0 else 16
            self.iva_spin.setValue(iva_porcentaje)
            
            # Actualizar totales
            self.actualizar_totales()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron cargar los datos de la factura: {e}")
            self.close()
            
    def agregar_producto_a_tabla(self):
        # Similar a CrearFactura
        producto_idx = self.producto_combo.currentIndex()
        if producto_idx < 0:
            return
            
        producto_id = self.productos[producto_idx][0]
        producto_nombre = self.productos[producto_idx][1]
        producto_precio = self.productos[producto_idx][2]
        cantidad = self.cantidad_spin.value()
        
        if cantidad <= 0:
            QMessageBox.warning(self, "Error", "La cantidad debe ser mayor a cero")
            return
            
        subtotal = producto_precio * cantidad
        
        # Verificar si el producto ya está en la tabla
        for row in range(self.tabla.rowCount()):
            if int(self.tabla.item(row, 0).text()) == producto_id:
                # Actualizar cantidad
                nueva_cantidad = int(self.tabla.item(row, 3).text()) + cantidad
                nuevo_subtotal = producto_precio * nueva_cantidad
                self.tabla.item(row, 3).setText(str(nueva_cantidad))
                self.tabla.item(row, 4).setText(f"{nuevo_subtotal:.2f}")
                self.actualizar_totales()
                return
        
        # Agregar nuevo producto
        row = self.tabla.rowCount()
        self.tabla.insertRow(row)
        
        self.tabla.setItem(row, 0, QTableWidgetItem(str(producto_id)))
        self.tabla.setItem(row, 1, QTableWidgetItem(producto_nombre))
        self.tabla.setItem(row, 2, QTableWidgetItem(f"{producto_precio:.2f}"))
        self.tabla.setItem(row, 3, QTableWidgetItem(str(cantidad)))
        self.tabla.setItem(row, 4, QTableWidgetItem(f"{subtotal:.2f}"))
        
        # Botón para eliminar fila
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
        btn_eliminar.clicked.connect(lambda _, r=row: self.eliminar_fila(r))
        self.tabla.setCellWidget(row, 5, btn_eliminar)
        
        self.actualizar_totales()
        
    def eliminar_fila(self, row):
        self.tabla.removeRow(row)
        self.actualizar_totales()
        
    def actualizar_totales(self):
        subtotal = 0
        for row in range(self.tabla.rowCount()):
            subtotal += float(self.tabla.item(row, 4).text())
            
        iva_porcentaje = self.iva_spin.value()
        iva_monto = subtotal * (iva_porcentaje / 100)
        total = subtotal + iva_monto
        
        self.subtotal_label.setText(f"Subtotal: ${subtotal:.2f}")
        self.iva_monto_label.setText(f"IVA: ${iva_monto:.2f}")
        self.total_label.setText(f"TOTAL: ${total:.2f}")
        
    def guardar_cambios(self):
        if self.tabla.rowCount() == 0:
            QMessageBox.warning(self, "Error", "Debe agregar al menos un producto")
            return
            
        cliente_id = self.cliente_combo.currentData()
        iva_porcentaje = self.iva_spin.value()
        
        items = []
        for row in range(self.tabla.rowCount()):
            producto_id = int(self.tabla.item(row, 0).text())
            precio = float(self.tabla.item(row, 2).text())
            cantidad = int(self.tabla.item(row, 3).text())
            
            items.append({
                'id': producto_id,
                'precio': precio,
                'cantidad': cantidad
            })
            
        try:
            actualizar_factura(self.factura_id, cliente_id, items, iva_porcentaje)
            QMessageBox.information(self, "Éxito", f"Factura #{self.factura_id} actualizada correctamente")
            self.close()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo actualizar la factura: {e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = ListadoFacturas()
    ventana.show()
    sys.exit(app.exec_())
