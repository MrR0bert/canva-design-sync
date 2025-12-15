import secrets
import hashlib
import base64

def generate_code_verifier():
    return secrets.token_urlsafe(64)

def generate_code_challenge(verifier):
    m = hashlib.sha256()
    m.update(verifier.encode("ascii"))
    return base64.urlsafe_b64encode(m.digest()).rstrip(b"=").decode("ascii")
