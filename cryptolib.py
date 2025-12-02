import base64
from Crypto.Cipher import AES
from Crypto.Hash import SHA256
from Crypto.Random import get_random_bytes


# ================= AES-256 ================= #

def aes_get_key(password: str) -> bytes:
    hasher = SHA256.new(password.encode("utf-8"))
    return hasher.digest()

def aes_encrypt(text: str, password: str) -> str:
    key = aes_get_key(password)
    cipher = AES.new(key, AES.MODE_EAX)
    ciphertext, tag = cipher.encrypt_and_digest(text.encode("utf-8"))
    data = cipher.nonce + tag + ciphertext
    return base64.b64encode(data).decode()

def aes_decrypt(text: str, password: str) -> str:
    raw = base64.b64decode(text)
    nonce = raw[:16]
    tag = raw[16:32]
    ciphertext = raw[32:]
    key = aes_get_key(password)
    cipher = AES.new(key, AES.MODE_EAX, nonce)
    return cipher.decrypt_and_verify(ciphertext, tag).decode()


# ================= XOR ================= #

def xor_encrypt(text: str, password: str) -> str:
    key = password.encode()
    data = text.encode()
    out = bytes([data[i] ^ key[i % len(key)] for i in range(len(data))])
    return base64.b64encode(out).decode()

def xor_decrypt(text: str, password: str) -> str:
    key = password.encode()
    data = base64.b64decode(text)
    out = bytes([data[i] ^ key[i % len(key)] for i in range(len(data))])
    return out.decode()


# ================= CAESAR ================= #

def caesar_encrypt(text: str, shift: int = 3) -> str:
    result = ""
    for ch in text:
        if ch.isalpha():
            base = ord("A") if ch.isupper() else ord("a")
            result += chr((ord(ch) - base + shift) % 26 + base)
        else:
            result += ch
    return result

def caesar_decrypt(text: str, shift: int = 3) -> str:
    return caesar_encrypt(text, -shift)


# ================= ROT13 ================= #

def rot13(text: str) -> str:
    return caesar_encrypt(text, 13)


# ================= BASE64 ================= #

def base64_encode(text: str) -> str:
    return base64.b64encode(text.encode()).decode()

def base64_decode(text: str) -> str:
    return base64.b64decode(text.encode()).decode()


# ================= SHA-256 ================= #

def sha256_hash(text: str) -> str:
    return SHA256.new(text.encode()).hexdigest()
