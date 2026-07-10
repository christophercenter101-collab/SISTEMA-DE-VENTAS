import io
from django.http import FileResponse, HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from .models import Factura


def generar_pdf_factura(factura_id):
    factura = Factura.objects.select_related('cliente').prefetch_related('detalles__producto').get(pk=factura_id)

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20*mm,
        leftMargin=20*mm,
        topMargin=20*mm,
        bottomMargin=20*mm,
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='RightAlign', alignment=2, fontSize=10))
    styles.add(ParagraphStyle(name='CenterAlign', alignment=1, fontSize=10))

    story = []

    # Título
    story.append(Paragraph('<b>FACTURA</b>', styles['Title']))
    story.append(Spacer(1, 10*mm))

    # Info de la factura
    info_data = [
        ['Factura #:', str(factura.id), 'Fecha:', factura.fecha_factura.strftime('%d/%m/%Y %H:%M')],
        ['Cliente:', factura.cliente.nombre_completo, 'Cédula/RUC:', factura.cliente.cedula],
    ]
    info_table = Table(info_data, colWidths=[30*mm, 60*mm, 30*mm, 50*mm])
    info_table.setStyle(TableStyle([
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTNAME', (2,0), (2,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 10),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 10*mm))

    # Tabla de detalles
    detalles_data = [['Producto', 'Cantidad', 'Precio Unit.', 'Subtotal']]
    for detalle in factura.detalles.all():
        detalles_data.append([
            detalle.producto.nombre,
            str(detalle.cantidad),
            f'${detalle.precio_unitario}',
            f'${detalle.subtotal}'
        ])

    detalles_table = Table(detalles_data, colWidths=[80*mm, 25*mm, 35*mm, 35*mm])
    detalles_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1e3a5f')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 10),
        ('BOTTOMPADDING', (0,0), (-1,0), 8),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#f8f9fa')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#dee2e6')),
        ('ALIGN', (1,1), (-1,-1), 'CENTER'),
        ('ALIGN', (3,1), (3,-1), 'RIGHT'),
        ('FONTSIZE', (0,1), (-1,-1), 9),
        ('BOTTOMPADDING', (0,1), (-1,-1), 6),
    ]))
    story.append(detalles_table)
    story.append(Spacer(1, 10*mm))

    # Totales
    totales_data = [
        ['', '', 'Subtotal:', f'${factura.subtotal}'],
        ['', '', 'IVA (15%):', f'${factura.iva}'],
        ['', '', 'TOTAL:', f'${factura.total}'],
    ]
    totales_table = Table(totales_data, colWidths=[80*mm, 25*mm, 35*mm, 35*mm])
    totales_table.setStyle(TableStyle([
        ('FONTNAME', (2,0), (2,-1), 'Helvetica-Bold'),
        ('FONTNAME', (2,2), (3,2), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 10),
        ('ALIGN', (2,0), (2,-1), 'RIGHT'),
        ('ALIGN', (3,0), (3,-1), 'RIGHT'),
        ('BACKGROUND', (2,2), (3,2), colors.HexColor('#f4a261')),
        ('TEXTCOLOR', (2,2), (3,2), colors.white),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(totales_table)

    doc.build(story)
    buffer.seek(0)
    return buffer


def generar_excel_factura(factura_id):
    factura = Factura.objects.select_related('cliente').prefetch_related('detalles__producto').get(pk=factura_id)

    buffer = io.BytesIO()
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = f'Factura_{factura.id}'

    # Estilos
    header_fill = PatternFill(start_color='1E3A5F', end_color='1E3A5F', fill_type='solid')
    header_font = Font(color='FFFFFF', bold=True, size=11)
    total_fill = PatternFill(start_color='F4A261', end_color='F4A261', fill_type='solid')
    total_font = Font(color='FFFFFF', bold=True, size=12)
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    # Título
    worksheet['A1'] = 'FACTURA'
    worksheet['A1'].font = Font(size=16, bold=True, color='1E3A5F')
    worksheet.merge_cells('A1:D1')
    worksheet['A1'].alignment = Alignment(horizontal='center')

    # Info factura
    worksheet['A3'] = 'Factura #:'
    worksheet['B3'] = factura.id
    worksheet['C3'] = 'Fecha:'
    worksheet['D3'] = factura.fecha_factura.strftime('%d/%m/%Y %H:%M')

    worksheet['A4'] = 'Cliente:'
    worksheet['B4'] = factura.cliente.nombre_completo
    worksheet['C4'] = 'Cédula/RUC:'
    worksheet['D4'] = factura.cliente.cedula

    # Encabezados de tabla
    row = 6
    headers = ['Producto', 'Cantidad', 'Precio Unitario', 'Subtotal']
    for col, header in enumerate(headers, 1):
        cell = worksheet.cell(row=row, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center')
        cell.border = thin_border

    # Detalles
    for detalle in factura.detalles.all():
        row += 1
        worksheet.cell(row=row, column=1, value=detalle.producto.nombre).border = thin_border
        worksheet.cell(row=row, column=2, value=detalle.cantidad).border = thin_border
        worksheet.cell(row=row, column=2).alignment = Alignment(horizontal='center')
        worksheet.cell(row=row, column=3, value=float(detalle.precio_unitario)).border = thin_border
        worksheet.cell(row=row, column=3).number_format = '$#,##0.00'
        worksheet.cell(row=row, column=4, value=float(detalle.subtotal)).border = thin_border
        worksheet.cell(row=row, column=4).number_format = '$#,##0.00'

    # Totales
    row += 2
    worksheet.cell(row=row, column=3, value='Subtotal:').font = Font(bold=True)
    worksheet.cell(row=row, column=4, value=float(factura.subtotal)).number_format = '$#,##0.00'

    row += 1
    worksheet.cell(row=row, column=3, value='IVA (15%):').font = Font(bold=True)
    worksheet.cell(row=row, column=4, value=float(factura.iva)).number_format = '$#,##0.00'

    row += 1
    worksheet.cell(row=row, column=3, value='TOTAL:').font = total_font
    worksheet.cell(row=row, column=3).fill = total_fill
    worksheet.cell(row=row, column=4, value=float(factura.total)).font = total_font
    worksheet.cell(row=row, column=4).fill = total_fill
    worksheet.cell(row=row, column=4).number_format = '$#,##0.00'

    # Ajustar anchos
    worksheet.column_dimensions['A'].width = 40
    worksheet.column_dimensions['B'].width = 12
    worksheet.column_dimensions['C'].width = 18
    worksheet.column_dimensions['D'].width = 18

    workbook.save(buffer)
    buffer.seek(0)
    return buffer
