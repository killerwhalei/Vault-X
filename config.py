
# Encryption
ENCRYPTION_PASSWORD = "VAULTX_SECURE_256"
import os
import hashlib

PASSWORD_FILE = "OWNER/owner_password.hash"

def save_password(password):
    hashed = hashlib.sha256(password.encode()).hexdigest()
    with open(PASSWORD_FILE, "w") as f:
        f.write(hashed)

def verify_password(password):
    if not os.path.exists(PASSWORD_FILE):
        return False
    hashed = hashlib.sha256(password.encode()).hexdigest()
    with open(PASSWORD_FILE) as f:
        return f.read() == hashed

