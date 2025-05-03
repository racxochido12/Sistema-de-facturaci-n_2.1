import sqlite3
from datetime import datetime
import os

class DatabaseManager:
    _instance = None
    
    def __new__(cls, db_name='facturacion.db'):
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
            cls._instance.db_name = db_name
            cls._instance.connection = None
            cls._instance.initialize_connection()
        return cls._instance
    
    def initialize_connection(self):
        """Inicializa la conexión a la base de datos"""
        try:
            # Asegurar que la conexión está cerrada si existe
            if self.connection:
                self.connection.close()
                
            # Crear nueva conexión
            self.connection = sqlite3.connect(self.db_name, check_same_thread=False)
            # Habilitar claves foráneas
            self.connection.execute("PRAGMA foreign_keys = ON")
            # Configurar para devolver filas como diccionarios
            self.connection.row_factory = sqlite3.Row
        except Exception as e:
            print(f"Error al inicializar la conexión: {e}")
            raise
    
    def get_connection(self):
        """Obtiene la conexión a la base de datos"""
        if self.connection is None:
            self.initialize_connection()
        return self.connection
    
    def execute_query(self, query, params=None):
        """Ejecuta una consulta SQL"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            conn.commit()
            return cursor
        except Exception as e:
            conn.rollback()
            print(f"Error en execute_query: {e}")
            raise e
    
    def fetch_all(self, query, params=None):
        """Ejecuta una consulta y devuelve todos los resultados"""
        try:
            cursor = self.execute_query(query, params)
            result = cursor.fetchall()
            return result
        except Exception as e:
            print(f"Error en fetch_all: {e}")
            raise e
    
    def fetch_one(self, query, params=None):
        """Ejecuta una consulta y devuelve un solo resultado"""
        try:
            cursor = self.execute_query(query, params)
            result = cursor.fetchone()
            return result
        except Exception as e:
            print(f"Error en fetch_one: {e}")
            raise e
    
    def create_tables(self):
        """Crea las tablas necesarias en la base de datos"""
        try:
            # Tabla de clientes
            self.execute_query('''
                CREATE TABLE IF NOT EXISTS clientes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    rfc TEXT NOT NULL UNIQUE,
                    direccion TEXT,
                    email TEXT
                )
            ''')
            
            # Tabla de productos
            self.execute_query('''
                CREATE TABLE IF NOT EXISTS productos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    descripcion TEXT,
                    precio REAL NOT NULL,
                    unidad TEXT,
                    clave_sat TEXT
                )
            ''')
            
            # Tabla de facturas
            self.execute_query('''
                CREATE TABLE IF NOT EXISTS facturas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cliente_id INTEGER NOT NULL,
                    fecha TEXT NOT NULL,
                    subtotal REAL,
                    iva REAL,
                    total REAL,
                    FOREIGN KEY(cliente_id) REFERENCES clientes(id)
                )
            ''')
            
            # Tabla de detalles de factura
            self.execute_query('''
                CREATE TABLE IF NOT EXISTS factura_detalle (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    factura_id INTEGER,
                    producto_id INTEGER,
                    cantidad INTEGER,
                    precio_unitario REAL,
                    subtotal REAL,
                    FOREIGN KEY(factura_id) REFERENCES facturas(id),
                    FOREIGN KEY(producto_id) REFERENCES productos(id)
                )
            ''')
            
            print("Tablas creadas correctamente")
        except Exception as e:
            print(f"Error al crear tablas: {e}")
            raise e
    
    def close(self):
        """Cierra la conexión a la base de datos"""
        if self.connection:
            self.connection.close()
            self.connection = None

# Instancia global del administrador de base de datos
db = DatabaseManager()

# Funciones para clientes
def agregar_cliente(nombre, rfc, direccion, email):
    """Agrega un nuevo cliente a la base de datos"""
    try:
        db.execute_query('''
            INSERT INTO clientes (nombre, rfc, direccion, email)
            VALUES (?, ?, ?, ?)
        ''', (nombre, rfc, direccion, email))
        return True
    except sqlite3.IntegrityError:
        raise Exception("Ya existe un cliente con ese RFC")
    except Exception as e:
        raise Exception(f"Error al agregar cliente: {e}")

def actualizar_cliente(cliente_id, nombre, rfc, direccion, email):
    """Actualiza los datos de un cliente existente"""
    try:
        db.execute_query('''
            UPDATE clientes 
            SET nombre = ?, rfc = ?, direccion = ?, email = ?
            WHERE id = ?
        ''', (nombre, rfc, direccion, email, cliente_id))
        return True
    except sqlite3.IntegrityError:
        raise Exception("Ya existe un cliente con ese RFC")
    except Exception as e:
        raise Exception(f"Error al actualizar cliente: {e}")

def eliminar_cliente(cliente_id):
    """Elimina un cliente de la base de datos"""
    try:
        # Verificar si el cliente tiene facturas asociadas
        facturas = db.fetch_all('''
            SELECT id FROM facturas WHERE cliente_id = ?
        ''', (cliente_id,))
        
        if facturas:
            raise Exception("No se puede eliminar el cliente porque tiene facturas asociadas")
            
        db.execute_query("DELETE FROM clientes WHERE id = ?", (cliente_id,))
        return True
    except Exception as e:
        raise Exception(f"Error al eliminar cliente: {e}")

def obtener_clientes():
    """Obtiene todos los clientes de la base de datos"""
    try:
        return db.fetch_all("SELECT id, nombre, rfc, email FROM clientes ORDER BY nombre")
    except Exception as e:
        print(f"Error al obtener clientes: {e}")
        raise Exception(f"No se pudieron cargar los clientes: {e}")

def obtener_cliente_por_id(cliente_id):
    """Obtiene un cliente por su ID"""
    try:
        return db.fetch_one("SELECT id, nombre, rfc, direccion, email FROM clientes WHERE id = ?", (cliente_id,))
    except Exception as e:
        print(f"Error al obtener cliente por ID: {e}")
        raise Exception(f"No se pudo cargar el cliente: {e}")

# Funciones para productos
def agregar_producto(nombre, descripcion, precio, unidad="", clave_sat=""):
    """Agrega un nuevo producto a la base de datos"""
    try:
        db.execute_query('''
            INSERT INTO productos (nombre, descripcion, precio, unidad, clave_sat)
            VALUES (?, ?, ?, ?, ?)
        ''', (nombre, descripcion, precio, unidad, clave_sat))
        return True
    except Exception as e:
        raise Exception(f"Error al agregar producto: {e}")

def actualizar_producto(producto_id, nombre, descripcion, precio, unidad, clave_sat):
    """Actualiza los datos de un producto existente"""
    try:
        db.execute_query('''
            UPDATE productos 
            SET nombre = ?, descripcion = ?, precio = ?, unidad = ?, clave_sat = ?
            WHERE id = ?
        ''', (nombre, descripcion, precio, unidad, clave_sat, producto_id))
        return True
    except Exception as e:
        raise Exception(f"Error al actualizar producto: {e}")

def eliminar_producto(producto_id):
    """Elimina un producto de la base de datos"""
    try:
        # Verificar si el producto está en alguna factura
        detalles = db.fetch_all('''
            SELECT id FROM factura_detalle WHERE producto_id = ?
        ''', (producto_id,))
        
        if detalles:
            raise Exception("No se puede eliminar el producto porque está asociado a facturas")
            
        db.execute_query("DELETE FROM productos WHERE id = ?", (producto_id,))
        return True
    except Exception as e:
        raise Exception(f"Error al eliminar producto: {e}")

def obtener_productos():
    """Obtiene todos los productos de la base de datos"""
    try:
        return db.fetch_all("SELECT id, nombre, precio, unidad FROM productos ORDER BY nombre")
    except Exception as e:
        print(f"Error al obtener productos: {e}")
        raise Exception(f"No se pudieron cargar los productos: {e}")

def obtener_productos_con_descripcion():
    """Obtiene todos los productos de la base de datos incluyendo la descripción"""
    try:
        return db.fetch_all("SELECT id, nombre, descripcion, precio, unidad FROM productos ORDER BY nombre")
    except Exception as e:
        print(f"Error al obtener productos con descripción: {e}")
        raise Exception(f"No se pudieron cargar los productos: {e}")

def obtener_producto_por_id(producto_id):
    """Obtiene un producto por su ID"""
    try:
        return db.fetch_one("SELECT id, nombre, descripcion, precio, unidad, clave_sat FROM productos WHERE id = ?", (producto_id,))
    except Exception as e:
        print(f"Error al obtener producto por ID: {e}")
        raise Exception(f"No se pudo cargar el producto: {e}")

# Funciones para facturas
def guardar_factura(cliente_id, items, iva_porcentaje=16):
    """Guarda una nueva factura en la base de datos"""
    conn = db.get_connection()
    cursor = conn.cursor()
    
    try:
        subtotal = sum(item['precio'] * item['cantidad'] for item in items)
        iva = round(subtotal * (iva_porcentaje / 100), 2)
        total = round(subtotal + iva, 2)
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute('''
            INSERT INTO facturas (cliente_id, fecha, subtotal, iva, total)
            VALUES (?, ?, ?, ?, ?)
        ''', (cliente_id, fecha, subtotal, iva, total))

        factura_id = cursor.lastrowid

        for item in items:
            subtotal_item = round(item['precio'] * item['cantidad'], 2)
            cursor.execute('''
                INSERT INTO factura_detalle (factura_id, producto_id, cantidad, precio_unitario, subtotal)
                VALUES (?, ?, ?, ?, ?)
            ''', (factura_id, item['id'], item['cantidad'], item['precio'], subtotal_item))

        conn.commit()
        return factura_id
    except Exception as e:
        conn.rollback()
        print(f"Error al guardar factura: {e}")
        raise Exception(f"Error al guardar factura: {e}")

def actualizar_factura(factura_id, cliente_id, items, iva_porcentaje=16):
    """Actualiza una factura existente"""
    conn = db.get_connection()
    cursor = conn.cursor()
    
    try:
        # Calcular totales
        subtotal = sum(item['precio'] * item['cantidad'] for item in items)
        iva = round(subtotal * (iva_porcentaje / 100), 2)
        total = round(subtotal + iva, 2)
        
        # Actualizar factura
        cursor.execute('''
            UPDATE facturas 
            SET cliente_id = ?, subtotal = ?, iva = ?, total = ?
            WHERE id = ?
        ''', (cliente_id, subtotal, iva, total, factura_id))
        
        # Eliminar detalles anteriores
        cursor.execute('DELETE FROM factura_detalle WHERE factura_id = ?', (factura_id,))
        
        # Insertar nuevos detalles
        for item in items:
            subtotal_item = round(item['precio'] * item['cantidad'], 2)
            cursor.execute('''
                INSERT INTO factura_detalle (factura_id, producto_id, cantidad, precio_unitario, subtotal)
                VALUES (?, ?, ?, ?, ?)
            ''', (factura_id, item['id'], item['cantidad'], item['precio'], subtotal_item))
            
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"Error al actualizar factura: {e}")
        raise Exception(f"Error al actualizar factura: {e}")

def eliminar_factura(factura_id):
    """Elimina una factura y sus detalles"""
    conn = db.get_connection()
    cursor = conn.cursor()
    
    try:
        # Eliminar detalles
        cursor.execute('DELETE FROM factura_detalle WHERE factura_id = ?', (factura_id,))
        
        # Eliminar factura
        cursor.execute('DELETE FROM facturas WHERE id = ?', (factura_id,))
        
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"Error al eliminar factura: {e}")
        raise Exception(f"Error al eliminar factura: {e}")

def obtener_facturas():
    """Obtiene todas las facturas de la base de datos"""
    try:
        return db.fetch_all('''
            SELECT f.id, c.nombre, f.fecha, f.total 
            FROM facturas f
            JOIN clientes c ON f.cliente_id = c.id
            ORDER BY f.id DESC
        ''')
    except Exception as e:
        print(f"Error al obtener facturas: {e}")
        raise Exception(f"No se pudieron cargar las facturas: {e}")

def obtener_facturas_con_productos():
    """Obtiene todas las facturas de la base de datos incluyendo los productos"""
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Obtener facturas
        cursor.execute('''
            SELECT f.id, c.nombre, f.fecha, f.total 
            FROM facturas f
            JOIN clientes c ON f.cliente_id = c.id
            ORDER BY f.id DESC
        ''')
        
        facturas_raw = cursor.fetchall()
        facturas = []
        
        for f in facturas_raw:
            # Obtener productos de cada factura
            cursor.execute('''
                SELECT p.nombre, fd.cantidad
                FROM factura_detalle fd
                JOIN productos p ON fd.producto_id = p.id
                WHERE fd.factura_id = ?
                LIMIT 3
            ''', (f[0],))
            
            productos_raw = cursor.fetchall()
            productos_str = ", ".join([f"{p[0]} (x{p[1]})" for p in productos_raw])
            
            # Contar total de productos
            cursor.execute('SELECT COUNT(*) FROM factura_detalle WHERE factura_id = ?', (f[0],))
            total_productos = cursor.fetchone()[0]
            
            # Si hay más de 3 productos, indicarlo
            if total_productos > 3:
                productos_str += f" y {total_productos - 3} más"
                
            # Si no hay productos, indicarlo
            if not productos_str:
                productos_str = "Sin productos"
                
            facturas.append({
                'id': f[0],
                'cliente': f[1],
                'fecha': f[2],
                'total': f[3],
                'productos': productos_str
            })
            
        return facturas
    except Exception as e:
        print(f"Error al obtener facturas con productos: {e}")
        raise Exception(f"No se pudieron cargar las facturas: {e}")

def obtener_factura_detalle(factura_id):
    """Obtiene los detalles de una factura por su ID"""
    conn = db.get_connection()
    cursor = conn.cursor()
    
    try:
        # Obtener datos de la factura
        cursor.execute('''
            SELECT f.id, f.fecha, c.nombre, c.rfc, c.direccion, f.subtotal, f.iva, f.total, c.id
            FROM facturas f
            JOIN clientes c ON f.cliente_id = c.id
            WHERE f.id = ?
        ''', (factura_id,))
        
        factura = cursor.fetchone()
        
        if not factura:
            return None
            
        # Obtener detalles de la factura
        cursor.execute('''
            SELECT fd.producto_id, p.nombre, fd.cantidad, fd.precio_unitario, fd.subtotal
            FROM factura_detalle fd
            JOIN productos p ON fd.producto_id = p.id
            WHERE fd.factura_id = ?
        ''', (factura_id,))
        
        detalles = cursor.fetchall()
        
        return {
            'factura': factura,
            'detalles': detalles
        }
    except Exception as e:
        print(f"Error al obtener detalles de factura: {e}")
        raise Exception(f"No se pudieron cargar los detalles de la factura: {e}")

# Inicializar base de datos
def inicializar_db():
    """Inicializa la base de datos creando las tablas necesarias"""
    try:
        # Verificar si el archivo de base de datos existe
        if not os.path.exists(db.db_name):
            print(f"Creando nueva base de datos: {db.db_name}")
        else:
            print(f"Usando base de datos existente: {db.db_name}")
            
        # Crear tablas
        db.create_tables()
        
        return True
    except Exception as e:
        print(f"Error al inicializar la base de datos: {e}")
        return False

# Función para insertar datos de prueba
def insertar_datos_prueba():
    """Inserta datos de prueba en la base de datos"""
    try:
        # Verificar si ya hay datos
        clientes = obtener_clientes()
        if len(clientes) > 0:
            print("Ya existen datos en la base de datos")
            return
            
        # Insertar clientes de prueba
        agregar_cliente("Cliente Ejemplo 1", "XAXX010101000", "Dirección Ejemplo 1", "cliente1@ejemplo.com")
        agregar_cliente("Cliente Ejemplo 2", "XEXX010101000", "Dirección Ejemplo 2", "cliente2@ejemplo.com")
        
        # Insertar productos de prueba
        agregar_producto("Producto 1", "Descripción del producto 1", 100.00, "pieza", "01010101")
        agregar_producto("Producto 2", "Descripción del producto 2", 200.00, "servicio", "02020202")
        agregar_producto("Producto 3", "Descripción del producto 3", 300.00, "kg", "03030303")
        
        print("Datos de prueba insertados correctamente")
    except Exception as e:
        print(f"Error al insertar datos de prueba: {e}")

if __name__ == "__main__":
    inicializar_db()
    insertar_datos_prueba()
