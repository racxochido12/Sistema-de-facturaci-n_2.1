from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from db.database import obtener_factura_detalle
import os

def generar_pdf_factura(factura_id, ruta_salida=None):
    """
    Genera un archivo PDF para una factura específica
    
    Args:
        factura_id: ID de la factura a generar
        ruta_salida: Ruta donde guardar el PDF (opcional)
        
    Returns:
        Ruta del archivo PDF generado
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
            ruta_salida = f"factura_{factura_id}.pdf"
            
        # Crear documento
        doc = SimpleDocTemplate(
            ruta_salida,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        # Estilos
        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(
            name='Titulo',
            parent=styles['Heading1'],
            alignment=TA_CENTER,
            textColor=colors.HexColor('#0D47A1')
        ))
        styles.add(ParagraphStyle(
            name='Subtitulo',
            parent=styles['Heading2'],
            textColor=colors.HexColor('#1976D2')
        ))
        styles.add(ParagraphStyle(
            name='Derecha',
            parent=styles['Normal'],
            alignment=TA_RIGHT
        ))
        
        # Elementos del documento
        elementos = []
        
        # Logo
        logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'logo.png')
        if os.path.exists(logo_path):
            logo = Image(logo_path)
            logo.drawHeight = 1 * inch
            logo.drawWidth = 1 * inch
            elementos.append(logo)
        
        # Título
        elementos.append(Paragraph(f"FACTURA #{factura[0]}", styles['Titulo']))
        elementos.append(Spacer(1, 0.25 * inch))
        
        # Información de la factura
        elementos.append(Paragraph(f"Fecha: {factura[1]}", styles['Normal']))
        elementos.append(Paragraph(f"Cliente: {factura[2]}", styles['Normal']))
        elementos.append(Paragraph(f"RFC: {factura[3]}", styles['Normal']))
        if factura[4]:
            elementos.append(Paragraph(f"Dirección: {factura[4]}", styles['Normal']))
        elementos.append(Spacer(1, 0.25 * inch))
        
        # Tabla de productos
        data = [["Producto", "Cantidad", "Precio Unit.", "Subtotal"]]
        
        for detalle in detalles:
            data.append([
                detalle[1],
                str(detalle[2]),
                f"${detalle[3]:.2f}",
                f"${detalle[4]:.2f}"
            ])
            
        # Añadir totales
        data.append(["", "", "Subtotal:", f"${factura[5]:.2f}"])
        data.append(["", "", "IVA:", f"${factura[6]:.2f}"])
        data.append(["", "", "Total:", f"${factura[7]:.2f}"])
        
        # Crear tabla
        tabla = Table(data, colWidths=[doc.width * 0.4, doc.width * 0.2, doc.width * 0.2, doc.width * 0.2])
        
        # Estilo de la tabla
        estilo_tabla = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0D47A1')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -4), colors.white),
            ('GRID', (0, 0), (-1, -4), 1, colors.black),
            ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
            ('FONTNAME', (0, -3), (-1, -1), 'Helvetica-Bold'),
            ('LINEABOVE', (0, -3), (-1, -3), 1, colors.black),
        ])
        
        tabla.setStyle(estilo_tabla)
        elementos.append(tabla)
        
        # Pie de página
        elementos.append(Spacer(1, 0.5 * inch))
        elementos.append(Paragraph("Gracias por su preferencia", styles['Normal']))
        
        # Construir documento
        doc.build(elementos)
        
        return ruta_salida
        
    except Exception as e:
        raise Exception(f"Error al generar PDF: {e}")
