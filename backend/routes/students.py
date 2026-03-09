import os
import uuid
from flask import Blueprint, request, jsonify, current_app, send_from_directory
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from backend import db, limiter
from backend.models import Student

bp = Blueprint('students', __name__, url_prefix='/api/students')

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

@bp.route('', methods=['POST'])
@limiter.limit("3 per minute")
def create_student():
    try:
        name = request.form.get('name', '').strip()
        mobile = request.form.get('mobile', '').strip()
        email = request.form.get('email', '').strip().lower()
        dob = request.form.get('dob', '')
        address = request.form.get('address', '').strip()
        latitude = request.form.get('latitude', type=float)
        longitude = request.form.get('longitude', type=float)
        device_info = request.form.get('device_info', '').strip()
        instagram_id = request.form.get('instagram_id', '').strip()
        
        if not name or not mobile or not email:
            return jsonify({'error': 'Name, mobile, and email are required'}), 400
        
        if Student.query.filter_by(email=email).first():
            return jsonify({'error': 'Email already registered'}), 409
        
        photo_path = None
        if 'photo' in request.files:
            file = request.files['photo']
            if file and file.filename and allowed_file(file.filename):
                ext = file.filename.rsplit('.', 1)[1].lower()
                filename = f"{uuid.uuid4()}.{ext}"
                filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                photo_path = filename
        
        from datetime import datetime
        student = Student(
            name=name,
            mobile=mobile,
            email=email,
            dob=datetime.strptime(dob, '%Y-%m-%d').date() if dob else None,
            address=address,
            latitude=latitude,
            longitude=longitude,
            device_info=device_info,
            instagram_id=instagram_id,
            photo_path=photo_path
        )
        
        db.session.add(student)
        db.session.commit()
        
        return jsonify(student.to_dict()), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('', methods=['GET'])
@login_required
def list_students():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    search = request.args.get('search', '').strip()
    
    query = Student.query
    if search:
        query = query.filter(
            (Student.name.ilike(f'%{search}%')) |
            (Student.mobile.ilike(f'%{search}%')) |
            (Student.email.ilike(f'%{search}%'))
        )
    
    pagination = query.order_by(Student.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'students': [s.to_dict() for s in pagination.items],
        'total': pagination.total,
        'page': page,
        'pages': pagination.pages
    })

@bp.route('/<int:id>', methods=['GET'])
def get_student(id):
    student = Student.query.get_or_404(id)
    return jsonify(student.to_dict())

@bp.route('/<int:id>', methods=['PUT'])
@login_required
def update_student(id):
    student = Student.query.get_or_404(id)
    
    try:
        if 'photo' in request.files:
            file = request.files['photo']
            if file and file.filename and allowed_file(file.filename):
                if student.photo_path:
                    old_path = os.path.join(current_app.config['UPLOAD_FOLDER'], student.photo_path)
                    if os.path.exists(old_path):
                        os.remove(old_path)
                
                ext = file.filename.rsplit('.', 1)[1].lower()
                filename = f"{uuid.uuid4()}.{ext}"
                filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                student.photo_path = filename
        
        data = request.form or request.get_json()
        
        if 'name' in data:
            student.name = data['name'].strip()
        if 'mobile' in data:
            student.mobile = data['mobile'].strip()
        if 'email' in data:
            new_email = data['email'].strip().lower()
            if new_email != student.email:
                if Student.query.filter_by(email=new_email).first():
                    return jsonify({'error': 'Email already in use'}), 409
                student.email = new_email
        if 'dob' in data and data['dob']:
            from datetime import datetime
            student.dob = datetime.strptime(data['dob'], '%Y-%m-%d').date()
        if 'address' in data:
            student.address = data['address'].strip()
        if 'latitude' in data:
            student.latitude = data['latitude']
        if 'longitude' in data:
            student.longitude = data['longitude']
        if 'device_info' in data:
            student.device_info = data['device_info']
        if 'instagram_id' in data:
            student.instagram_id = data['instagram_id'].strip()
        
        db.session.commit()
        return jsonify(student.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:id>', methods=['DELETE'])
@login_required
def delete_student(id):
    student = Student.query.get_or_404(id)
    
    try:
        if student.photo_path:
            filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], student.photo_path)
            if os.path.exists(filepath):
                os.remove(filepath)
        
        db.session.delete(student)
        db.session.commit()
        
        return jsonify({'message': 'Student deleted successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/search', methods=['GET'])
@login_required
def search_students():
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify({'students': []})
    
    students = Student.query.filter(
        (Student.name.ilike(f'%{query}%')) |
        (Student.mobile.ilike(f'%{query}%')) |
        (Student.email.ilike(f'%{query}%'))
    ).limit(50).all()
    
    return jsonify({'students': [s.to_dict() for s in students]})

@bp.route('/stats', methods=['GET'])
@login_required
def get_stats():
    from datetime import datetime, timedelta
    
    total = Student.query.count()
    today = datetime.utcnow().date()
    today_start = datetime.combine(today, datetime.min.time())
    today_count = Student.query.filter(Student.created_at >= today_start).count()
    
    with_location = Student.query.filter(
        Student.latitude.isnot(None),
        Student.longitude.isnot(None)
    ).count()
    
    return jsonify({
        'total': total,
        'today': today_count,
        'with_location': with_location
    })

@bp.route('/photo/<filename>')
def serve_photo(filename):
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)
