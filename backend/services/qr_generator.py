import io
import qrcode
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers import RoundedModuleDrawer

def generate_qr_image(data, box_size=10):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=box_size,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    img = qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=RoundedModuleDrawer()
    )
    
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    return buffer.getvalue()

def generate_vcard_qr(student):
    vcard = f"""BEGIN:VCARD
VERSION:3.0
FN:{student.name}
TEL:{student.mobile}
EMAIL:{student.email}
END:VCARD"""
    return generate_qr_image(vcard)

def generate_whatsapp_qr(student, base_url):
    clean_phone = ''.join(c for c in student.mobile if c.isdigit())
    whatsapp_url = f"https://wa.me/{clean_phone}"
    return generate_qr_image(whatsapp_url)

def generate_facebook_qr(student, base_url):
    if student.facebook_url:
        return generate_qr_image(student.facebook_url)
    return generate_qr_image(f"{base_url}/profile/{student.id}")

def generate_install_qr(base_url):
    return generate_qr_image(base_url)

def generate_profile_qr(student, base_url):
    profile_url = f"{base_url}/profile/{student.id}"
    return generate_qr_image(profile_url)

def generate_location_qr(student):
    if student.latitude and student.longitude:
        maps_url = f"https://www.google.com/maps?q={student.latitude},{student.longitude}"
        return generate_qr_image(maps_url)
    return None

def generate_all_qr_codes(student, base_url):
    return {
        'vcard': f"/api/qr/vcard/{student.id}",
        'whatsapp': f"/api/qr/whatsapp/{student.id}",
        'facebook': f"/api/qr/facebook/{student.id}" if student.facebook_url else None,
        'install': f"/api/qr/install/{student.id}",
        'profile': f"/api/qr/profile/{student.id}",
        'location': f"/api/qr/location/{student.id}" if student.latitude and student.longitude else None
    }
