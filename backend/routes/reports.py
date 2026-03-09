import os
import io
import csv
from datetime import datetime
from flask import Blueprint, request, jsonify, make_response, send_file, current_app
from flask_login import login_required
from openpyxl import Workbook
from backend.models import Student

bp = Blueprint('reports', __name__, url_prefix='/api')

@bp.route('/export/csv')
@login_required
def export_csv():
    students = Student.query.all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Name', 'Mobile', 'Email', 'Instagram', 'DOB', 'Address', 
                     'Latitude', 'Longitude', 'Created At'])
    
    for s in students:
        writer.writerow([
            s.id, s.name, s.mobile, s.email,
            s.instagram_id or '',
            s.dob.isoformat() if s.dob else '',
            s.address or '', s.latitude or '', s.longitude or '',
            s.created_at.isoformat() if s.created_at else ''
        ])
    
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = 'attachment; filename=students.csv'
    return response

@bp.route('/export/excel')
@login_required
def export_excel():
    students = Student.query.all()
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Students"
    
    headers = ['ID', 'Name', 'Mobile', 'Email', 'Instagram', 'DOB', 'Address', 
               'Latitude', 'Longitude', 'Created At']
    ws.append(headers)
    
    for s in students:
        ws.append([
            s.id, s.name, s.mobile, s.email,
            s.instagram_id or '',
            s.dob.isoformat() if s.dob else '',
            s.address or '', s.latitude or '', s.longitude or '',
            s.created_at.isoformat() if s.created_at else ''
        ])
    
    for col in ws.columns:
        max_length = 0
        column = col[0].column_letter
        for cell in col:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        ws.column_dimensions[column].width = max_length + 2
    
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name='students.xlsx'
    )

@bp.route('/export/pdf/<int:id>')
@login_required
def export_pdf(id):
    from backend.services.pdf_generator import generate_student_pdf
    student = Student.query.get_or_404(id)
    
    pdf_data = generate_student_pdf(student)
    
    return send_file(
        io.BytesIO(pdf_data),
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'student_{id}_report.pdf'
    )

@bp.route('/export/all-pdf')
@login_required
def export_all_pdf():
    from backend.services.pdf_generator import generate_all_students_pdf
    students = Student.query.order_by(Student.id).all()
    base_url = request.host_url.rstrip('/')
    
    pdf_data = generate_all_students_pdf(students, base_url)
    
    return send_file(
        io.BytesIO(pdf_data),
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'all_students_report_{datetime.now().strftime("%Y%m%d_%H%M")}.pdf'
    )

@bp.route('/qr/<int:id>')
@login_required
def get_qr_codes(id):
    from backend.services.qr_generator import generate_all_qr_codes
    student = Student.query.get_or_404(id)
    
    base_url = request.host_url.rstrip('/')
    qrs = generate_all_qr_codes(student, base_url)
    
    return jsonify(qrs)

@bp.route('/qr/vcard/<int:id>')
def qr_vcard(id):
    from backend.services.qr_generator import generate_vcard_qr
    student = Student.query.get_or_404(id)
    
    qr_data = generate_vcard_qr(student)
    return send_file(
        io.BytesIO(qr_data),
        mimetype='image/png',
        as_attachment=True,
        download_name=f'vcard_{id}.png'
    )

@bp.route('/qr/whatsapp/<int:id>')
def qr_whatsapp(id):
    from backend.services.qr_generator import generate_whatsapp_qr
    student = Student.query.get_or_404(id)
    
    base_url = request.host_url.rstrip('/')
    qr_data = generate_whatsapp_qr(student, base_url)
    return send_file(
        io.BytesIO(qr_data),
        mimetype='image/png',
        as_attachment=True,
        download_name=f'whatsapp_{id}.png'
    )

@bp.route('/qr/location/<int:id>')
def qr_location(id):
    from backend.services.qr_generator import generate_location_qr
    student = Student.query.get_or_404(id)
    
    qr_data = generate_location_qr(student)
    return send_file(
        io.BytesIO(qr_data),
        mimetype='image/png',
        as_attachment=True,
        download_name=f'location_{id}.png'
    )

@bp.route('/qr/profile/<int:id>')
def qr_profile(id):
    from backend.services.qr_generator import generate_profile_qr
    student = Student.query.get_or_404(id)
    
    base_url = request.host_url.rstrip('/')
    qr_data = generate_profile_qr(student, base_url)
    return send_file(
        io.BytesIO(qr_data),
        mimetype='image/png',
        as_attachment=True,
        download_name=f'profile_{id}.png'
    )

@bp.route('/qr/facebook/<int:id>')
def qr_facebook(id):
    from backend.services.qr_generator import generate_facebook_qr
    student = Student.query.get_or_404(id)
    
    base_url = request.host_url.rstrip('/')
    qr_data = generate_facebook_qr(student, base_url)
    return send_file(
        io.BytesIO(qr_data),
        mimetype='image/png',
        as_attachment=True,
        download_name=f'facebook_{id}.png'
    )

@bp.route('/qr/install/<int:id>')
def qr_install(id):
    from backend.services.qr_generator import generate_install_qr
    base_url = request.host_url.rstrip('/')
    qr_data = generate_install_qr(base_url)
    return send_file(
        io.BytesIO(qr_data),
        mimetype='image/png',
        as_attachment=True,
        download_name=f'install_{id}.png'
    )
