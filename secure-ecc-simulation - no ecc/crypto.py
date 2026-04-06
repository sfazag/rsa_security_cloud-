# crypto.py
import os
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.exceptions import InvalidSignature

class RSASecureStorage:
    def __init__(self):
        # Thiết lập đường dẫn lưu trữ khóa RSA
        self.keys_dir = os.path.join(os.path.dirname(__file__), "keys_rsa")
        self.private_key_path = os.path.join(self.keys_dir, "private_key_rsa.pem")
        self.public_key_path = os.path.join(self.keys_dir, "public_key_rsa.pem")
        os.makedirs(self.keys_dir, exist_ok=True)

    def generate_keys(self):
        """Tạo cặp khóa RSA 4096-bit nếu chưa tồn tại."""
        if os.path.exists(self.private_key_path):
            print("🔑 Đã tồn tại khóa RSA")
            return
        
        # Tạo khóa RSA (Quá trình này tốn CPU hơn ECC)
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=4096
        )
        public_key = private_key.public_key()

        # Lưu Private Key
        with open(self.private_key_path, "wb") as f:
            f.write(private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            ))
            
        # Lưu Public Key
        with open(self.public_key_path, "wb") as f:
            f.write(public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            ))
        print("✅ Đã tạo RSA Key Pair (4096-bit)")

    def load_private_key(self):
        with open(self.private_key_path, "rb") as f:
            return serialization.load_pem_private_key(f.read(), password=None)

    def load_public_key(self):
        with open(self.public_key_path, "rb") as f:
            return serialization.load_pem_public_key(f.read())

    # ==================== RSA WRAP AES KEY (UPLOAD) ====================
    def rsa_encrypt_aes_key(self, aes_key: bytes):
        """Bọc khóa AES bằng RSA-OAEP."""
        public_key = self.load_public_key()
        
        # Sử dụng đệm OAEP với SHA-256
        ciphertext = public_key.encrypt(
            aes_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return {"ciphertext": ciphertext}

    # ==================== RSA UNWRAP AES KEY (DOWNLOAD) ====================
    def rsa_decrypt_aes_key(self, wrapped: dict):
        """Giải mã lớp bọc RSA để lấy lại khóa AES gốc."""
        private_key = self.load_private_key()
        
        aes_key = private_key.decrypt(
            wrapped["ciphertext"],
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return aes_key

    # ==================== RSA-PSS: KÝ SỐ (AUTHENTICATION) ====================
    def sign_manifest(self, manifest_bytes: bytes):
        """Ký số bằng RSA-PSS."""
        private_key = self.load_private_key()
        signature = private_key.sign(
            manifest_bytes,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return signature

    def verify_signature(self, manifest_bytes: bytes, signature: bytes):
        """Xác thực chữ ký RSA-PSS."""
        public_key = self.load_public_key()
        try:
            public_key.verify(
                signature,
                manifest_bytes,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except InvalidSignature:
            return False