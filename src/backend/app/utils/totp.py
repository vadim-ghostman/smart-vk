"""
TOTP (Time-based One-Time Password) utility functions for Google Authenticator support
"""
import pyotp
import qrcode
import base64
import io
import secrets
from typing import Tuple


def generate_totp_secret() -> str:
    """Generate a new TOTP secret key"""
    return pyotp.random_base32()


def generate_totp_qr_code(secret: str, user_email: str, issuer: str = "Výberko") -> str:
    """
    Generate QR code data URL for TOTP setup
    
    Args:
        secret: TOTP secret key
        user_email: User's email address
        issuer: Application name
    
    Returns:
        Data URL for QR code image
    """
    totp_uri = pyotp.totp.TOTP(secret).provisioning_uri(
        name=user_email,
        issuer_name=issuer
    )
    
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(totp_uri)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to base64 data URL
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    img_data = buffer.getvalue()
    img_base64 = base64.b64encode(img_data).decode()
    
    return f"data:image/png;base64,{img_base64}"


def verify_totp_code(secret: str, code: str, window: int = 1) -> bool:
    """
    Verify a TOTP code against a secret
    
    Args:
        secret: TOTP secret key
        code: 6-digit code to verify
        window: Time window for verification (default: 1)
    
    Returns:
        True if code is valid, False otherwise
    """
    totp = pyotp.TOTP(secret)
    return totp.verify(code, valid_window=window)


def generate_backup_codes(count: int = 10) -> list[str]:
    """
    Generate backup codes for TOTP recovery
    
    Args:
        count: Number of backup codes to generate
    
    Returns:
        List of backup codes
    """
    return [secrets.token_hex(4).upper() for _ in range(count)]


def get_current_totp_code(secret: str) -> str:
    """
    Get the current TOTP code for a secret (useful for testing)
    
    Args:
        secret: TOTP secret key
    
    Returns:
        Current 6-digit TOTP code
    """
    totp = pyotp.TOTP(secret)
    return totp.now()