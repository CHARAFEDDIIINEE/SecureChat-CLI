import os
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.backends import default_backend

KEYS_DIR = "keys"
os.makedirs(KEYS_DIR, exist_ok=True)

def generate_rsa_keypair(username: str):
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_key = private_key.public_key()

    # Save private key
    with open(f"{KEYS_DIR}/{username}_private.pem", "wb") as f:
        f.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption()
        ))

    # Save public key
    with open(f"{KEYS_DIR}/{username}_public.pem", "wb") as f:
        f.write(public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ))

def load_public_key(username: str):
    with open(f"{KEYS_DIR}/{username}_public.pem", "rb") as f:
        return serialization.load_pem_public_key(f.read(), backend=default_backend())

def load_private_key(username: str):
    with open(f"{KEYS_DIR}/{username}_private.pem", "rb") as f:
        return serialization.load_pem_private_key(f.read(), password=None, backend=default_backend())

def encrypt_message(plaintext: str, receiver: str) -> dict:
    # Generate AES session key
    aes_key = AESGCM.generate_key(bit_length=128)
    aesgcm = AESGCM(aes_key)
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode(), None)

    # Encrypt AES key with receiver's public key
    public_key = load_public_key(receiver)
    enc_aes_key = public_key.encrypt(
        aes_key,
        padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
    )

    return {
        "enc_aes_key": enc_aes_key.hex(),
        "nonce": nonce.hex(),
        "ciphertext": ciphertext.hex()
    }

def decrypt_message(payload: dict, username: str) -> str:
    private_key = load_private_key(username)
    aes_key = private_key.decrypt(
        bytes.fromhex(payload["enc_aes_key"]),
        padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
    )
    aesgcm = AESGCM(aes_key)
    plaintext = aesgcm.decrypt(
        bytes.fromhex(payload["nonce"]),
        bytes.fromhex(payload["ciphertext"]),
        None
    )
    return plaintext.decode()
