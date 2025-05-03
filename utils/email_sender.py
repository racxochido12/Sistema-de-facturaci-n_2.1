import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
import os
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox, QCheckBox

class ConfiguracionEmail(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configuración de Correo Electrónico")
        self.setMinimumSize(400, 300)
        
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel("Servidor SMTP:"))
        self.servidor_input = QLineEdit("smtp.gmail.com")
        layout.addWidget(self.servidor_input)
        
        layout.addWidget(QLabel("Puerto:"))
        self.puerto_input = QLineEdit("587")
        layout.addWidget(self.puerto_input)
        
        layout.addWidget(QLabel("Email:"))
        self.email_input = QLineEdit()
        layout.addWidget(self.email_input)
        
        layout.addWidget(QLabel("Contraseña:"))
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password_input)
        
        self.guardar_config = QCheckBox("Guardar configuración para futuros envíos")
        self.guardar_config.setChecked(True)
        layout.addWidget(self.guardar_config)
        
        btn_guardar = QPushButton("Guardar")
        btn_guardar.clicked.connect(self.accept)
        layout.addWidget(btn_guardar)
        
        # Cargar configuración guardada si existe
        self.cargar_configuracion()
        
    def cargar_configuracion(self):
        try:
            import json
            import os
            
            config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config', 'email_config.json')
            
            if os.path.exists(config_path):
                with open(config_path, 'r') as f:
                    config = json.load(f)
                    
                self.servidor_input.setText(config.get('servidor', ''))
                self.puerto_input.setText(str(config.get('puerto', '')))
                self.email_input.setText(config.get('email', ''))
                # No cargar contraseña por seguridad
        except Exception as e:
            print(f"Error al cargar configuración de email: {e}")
            
    def guardar_configuracion(self):
        if not self.guardar_config.isChecked():
            return
            
        try:
            import json
            import os
            
            config_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config')
            
            # Crear directorio si no existe
            if not os.path.exists(config_dir):
                os.makedirs(config_dir)
                
            config_path = os.path.join(config_dir, 'email_config.json')
            
            config = {
                'servidor': self.servidor_input.text(),
                'puerto': int(self.puerto_input.text()),
                'email': self.email_input.text(),
                # No guardar contraseña por seguridad
            }
            
            with open(config_path, 'w') as f:
                json.dump(config, f)
                
        except Exception as e:
            print(f"Error al guardar configuración de email: {e}")

def obtener_configuracion_email(parent=None):
    """Obtiene la configuración de correo electrónico del usuario"""
    dialog = ConfiguracionEmail(parent)
    result = dialog.exec_()
    
    if result == QDialog.Accepted:
        config = {
            'servidor': dialog.servidor_input.text(),
            'puerto': int(dialog.puerto_input.text()),
            'email': dialog.email_input.text(),
            'password': dialog.password_input.text()
        }
        
        # Guardar configuración si está marcada la opción
        dialog.guardar_configuracion()
        
        return config
    else:
        return None

def enviar_email(destinatario, asunto, mensaje, adjuntos=None, parent=None):
    """
    Envía un correo electrónico
    
    Args:
        destinatario: Email del destinatario
        asunto: Asunto del correo
        mensaje: Cuerpo del mensaje
        adjuntos: Lista de rutas de archivos adjuntos (opcional)
        parent: Widget padre para mostrar diálogos (opcional)
        
    Returns:
        True si se envió correctamente, False en caso contrario
    """
    # Obtener configuración
    config = obtener_configuracion_email(parent)
    
    if not config:
        raise Exception("Configuración de correo cancelada")
        
    try:
        # Crear mensaje
        msg = MIMEMultipart()
        msg['From'] = config['email']
        msg['To'] = destinatario
        msg['Subject'] = asunto
        
        # Agregar cuerpo del mensaje
        msg.attach(MIMEText(mensaje, 'plain'))
        
        # Agregar adjuntos
        if adjuntos:
            for adjunto in adjuntos:
                with open(adjunto, 'rb') as f:
                    part = MIMEApplication(f.read(), Name=os.path.basename(adjunto))
                    part['Content-Disposition'] = f'attachment; filename="{os.path.basename(adjunto)}"'
                    msg.attach(part)
        
        # Conectar al servidor SMTP
        server = smtplib.SMTP(config['servidor'], config['puerto'])
        server.starttls()
        server.login(config['email'], config['password'])
        
        # Enviar correo
        server.send_message(msg)
        server.quit()
        
        return True
    except Exception as e:
        raise Exception(f"Error al enviar correo: {e}")
