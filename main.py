import sys
import os
from PyQt5.QtWidgets import QApplication
from ui.menu import MenuPrincipal
from db.database import inicializar_db

def verificar_directorios():
    """Verifica que existan los directorios necesarios"""
    directorios = ['assets', 'db', 'ui', 'utils', 'config']
    for directorio in directorios:
        if not os.path.exists(directorio):
            print(f"Creando directorio: {directorio}")
            os.makedirs(directorio)

def main():
    """Función principal del programa"""
    verificar_directorios()
    inicializar_db()
    
    app = QApplication(sys.argv)
    ventana = MenuPrincipal()
    ventana.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
