# Sistema de Facturación Mejorado

Este es un sistema de facturación completo desarrollado en Python con PyQt5, diseñado para gestionar clientes, productos y facturas de manera eficiente.

## Características

- **Interfaz gráfica moderna** con soporte para modo oscuro
- **Gestión de clientes** con búsqueda, edición y eliminación
- **Gestión de productos** con búsqueda, descripción detallada, edición y eliminación
- **Gestión de facturas** con búsqueda, vista previa, edición y eliminación
- **Exportación de facturas** a PDF y XML con selección de ubicación
- **Envío de facturas** por correo electrónico
- **Base de datos SQLite** para almacenamiento persistente

## Requisitos

- Python 3.8 o superior (probado con Python 3.13)
- PyQt5 y ReportLab (se instalan con `requirements.txt`)

## Instalación

1. Asegúrate de tener Python instalado en tu sistema
2. Instala las dependencias necesarias:

```
pip install -r requirements.txt
```

3. Ejecuta el programa:

```
python main.py
```

La primera vez se crea sola la base de datos `facturacion.db`. Esa base, las facturas exportadas (`factura_*.pdf`, `factura_*.xml`) y la carpeta `config/` con la configuración de correo se quedan en tu computadora: el archivo `.gitignore` evita que se suban a GitHub.

## Estructura del Proyecto

- **assets/**: Recursos gráficos (logo, imágenes)
- **db/**: Módulo de base de datos
- **ui/**: Interfaces de usuario
- **utils/**: Utilidades (generación de PDF, XML, envío de correos)
- **config/**: Configuración de correo (se crea al usar el programa; no se sube a GitHub)
- **main.py**: Punto de entrada principal

## Uso

### Menú Principal

El menú principal permite acceder a todas las funcionalidades del sistema:
- Gestión de clientes
- Gestión de productos
- Gestión de facturas
- Creación de facturas

### Clientes

- Ver listado de clientes con buscador
- Agregar nuevos clientes
- Editar datos de clientes existentes
- Eliminar clientes (si no tienen facturas asociadas)

### Productos

- Ver listado de productos con buscador
- Ver descripción detallada de productos
- Agregar nuevos productos
- Editar datos de productos existentes
- Eliminar productos (si no están en facturas)

### Facturas

- Ver listado de facturas con buscador
- Ver productos incluidos en cada factura
- Crear nuevas facturas
- Editar facturas existentes
- Eliminar facturas
- Exportar facturas a PDF y XML
- Ver vista previa de facturas
- Enviar facturas por correo electrónico

## Modo Oscuro

Todas las interfaces incluyen un toggle para activar/desactivar el modo oscuro, que se sincroniza entre todas las ventanas abiertas.

## Licencia

Este software es propiedad de su creador y está protegido por las leyes de derechos de autor.
Creador Óscar Armando Ramírez Hernández