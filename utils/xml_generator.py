import xml.dom.minidom as minidom
import xml.etree.ElementTree as ET
from datetime import datetime
from db.database import obtener_factura_detalle

def generar_xml_factura(factura_id, ruta_salida=None):
    """
    Genera un archivo XML para una factura específica
    
    Args:
        factura_id: ID de la factura a generar
        ruta_salida: Ruta donde guardar el XML (opcional)
        
    Returns:
        Ruta del archivo XML generado
    """
    try:
        # Obtener datos de la factura
        datos = obtener_factura_detalle(factura_id)
        
        if not datos:
            raise Exception(f"No se encontró la factura con ID {factura_id}")
            
        factura = datos['factura']
        detalles = datos['detalles']
        
        # Definir nombre del archivo
        if not ruta_salida:
            ruta_salida = f"factura_{factura_id}.xml"
            
        # Crear estructura XML
        root = ET.Element("Factura")
        root.set("version", "1.0")
        root.set("fecha", datetime.now().strftime("%Y-%m-%d"))
        
        # Información de la factura
        info = ET.SubElement(root, "Informacion")
        ET.SubElement(info, "Folio").text = str(factura[0])
        ET.SubElement(info, "Fecha").text = factura[1]
        ET.SubElement(info, "Subtotal").text = str(factura[5])
        ET.SubElement(info, "IVA").text = str(factura[6])
        ET.SubElement(info, "Total").text = str(factura[7])
        
        # Información del cliente
        cliente = ET.SubElement(root, "Cliente")
        ET.SubElement(cliente, "Nombre").text = factura[2]
        ET.SubElement(cliente, "RFC").text = factura[3]
        ET.SubElement(cliente, "Direccion").text = factura[4] if factura[4] else ""
        
        # Conceptos
        conceptos = ET.SubElement(root, "Conceptos")
        
        for detalle in detalles:
            concepto = ET.SubElement(conceptos, "Concepto")
            ET.SubElement(concepto, "Descripcion").text = detalle[1]
            ET.SubElement(concepto, "Cantidad").text = str(detalle[2])
            ET.SubElement(concepto, "PrecioUnitario").text = str(detalle[3])
            ET.SubElement(concepto, "Importe").text = str(detalle[4])
        
        # Crear XML formateado
        xmlstr = minidom.parseString(ET.tostring(root)).toprettyxml(indent="   ")
        
        # Guardar archivo
        with open(ruta_salida, "w", encoding="utf-8") as f:
            f.write(xmlstr)
            
        return ruta_salida
        
    except Exception as e:
        raise Exception(f"Error al generar XML: {e}")
