# main.py
import os
import json
import time
import psutil
import traceback
from datetime import datetime
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from crypto import RSASecureStorage  # Đã đổi sang RSA
from file_handler import split_file
from storage_simulator import save_fragment, save_manifest, load_manifest, list_files
from config import UPLOADS_PATH, DOWNLOADS_PATH, SIMULATED_CLOUD_PATH

# Cấu hình đường dẫn
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOADS_PATH = os.path.join(BASE_DIR, "uploads")
DOWNLOADS_PATH = os.path.join(BASE_DIR, "downloads")
CLOUD_FRAGMENTS_DIR = os.path.join(BASE_DIR, SIMULATED_CLOUD_PATH, "fragments")

os.makedirs(UPLOADS_PATH, exist_ok=True)
os.makedirs(DOWNLOADS_PATH, exist_ok=True)

rsa_crypto = RSASecureStorage()

def get_memory_usage():
    try:
        process = psutil.Process(os.getpid())
        return process.memory_info().rss / (1024 * 1024)
    except:
        return 0.0

def main():
    print("🔑 Đang khởi tạo hệ mật RSA...")
    rsa_crypto.generate_keys()
    
    print("\n" + "="*75)
    print("🚀 SECURE CLOUD STORAGE MOCKUP - RSA VERSION")
    print("="*75)

    while True:
        print("\n1. Upload file (RSA + AES-GCM)")
        print("2. Download file (RSA + AES-GCM)")
        print("3. Xem danh sách file trên Cloud")
        print("4. Thoát")
        
        choice = input("\nChọn chức năng (1-4): ").strip()

        if choice == "1":
            filename = input("Nhập tên file trong uploads/: ").strip()
            filepath = os.path.join(UPLOADS_PATH, filename)

            if not os.path.exists(filepath):
                print(f"❌ Không tìm thấy file!"); continue

            try:
                file_size_mb = os.path.getsize(filepath) / (1024 * 1024)
                file_id = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_RSA_{filename}"
                
                start_time = time.perf_counter()

                # 1. RSA Wrap AES Key
                aes_key = os.urandom(32)
                wrapped = rsa_crypto.rsa_encrypt_aes_key(aes_key)
                wrapped_hex = {"ciphertext": wrapped["ciphertext"].hex()}

                # 2. Fragmentation & Encryption
                fragments, original_size = split_file(filepath)
                manifest = {
                    "file_id": file_id, "original_filename": filename,
                    "original_size": original_size, "algorithm": "RSA-4096",
                    "wrapped_aes": wrapped_hex, "fragments": []
                }

                for frag in fragments:
                    iv = os.urandom(12)
                    cipher = Cipher(algorithms.AES(aes_key), modes.GCM(iv))
                    encryptor = cipher.encryptor()
                    ciphertext = encryptor.update(frag["data"]) + encryptor.finalize()
                    
                    encrypted_data = iv + encryptor.tag + ciphertext
                    save_fragment(file_id, frag["index"], encrypted_data)
                    manifest["fragments"].append({"index": frag["index"], "checksum": frag["checksum"]})

                # 3. RSA-PSS Sign
                manifest_json_bytes = json.dumps(manifest, sort_keys=True).encode('utf-8')
                signature = rsa_crypto.sign_manifest(manifest_json_bytes)
                manifest["signature"] = signature.hex()
                save_manifest(file_id, manifest)

                duration = time.perf_counter() - start_time
                print(f"\n📊 --- KẾT QUẢ HIỆU SUẤT UPLOAD (RSA) ---")
                print(f"⏱  Thời gian: {duration:.4f} giây")
                print(f"🚀 Thông lượng: {file_size_mb/duration:.2f} MB/s")
                print(f"🧠 RAM: {get_memory_usage():.2f} MB")
                print(f"✅ Thành công! ID: {file_id}")
            except Exception as e:
                traceback.print_exc()

        elif choice == "2":
            files = list_files()
            if not files: print("📭 Cloud trống."); continue
            
            for idx, f in enumerate(files): print(f"  {idx+1}. {f}")
            
            try:
                f_choice = input("\nChọn số: ").strip()
                selected_id = files[int(f_choice)-1]
                
                start_time = time.perf_counter()
                manifest = load_manifest(selected_id)
                sig_hex = manifest.pop("signature")
                manifest_bytes = json.dumps(manifest, sort_keys=True).encode('utf-8')
                
                if not rsa_crypto.verify_signature(manifest_bytes, bytes.fromhex(sig_hex)):
                    print("❌ Chữ ký sai!"); continue

                wrapped_bytes = {"ciphertext": bytes.fromhex(manifest["wrapped_aes"]["ciphertext"])}
                aes_key = rsa_crypto.rsa_decrypt_aes_key(wrapped_bytes)

                decrypted_chunks = []
                for frag_info in manifest["fragments"]:
                    frag_path = os.path.join(CLOUD_FRAGMENTS_DIR, f"{selected_id}_frag_{frag_info['index']:03d}.enc")
                    with open(frag_path, "rb") as f:
                        data = f.read()
                    
                    iv, tag, ciphertext = data[:12], data[12:28], data[28:]
                    cipher = Cipher(algorithms.AES(aes_key), modes.GCM(iv, tag))
                    decryptor = cipher.decryptor()
                    decrypted_chunks.append(decryptor.update(ciphertext) + decryptor.finalize())

                out_path = os.path.join(DOWNLOADS_PATH, "RSA_RESTORED_" + manifest["original_filename"])
                with open(out_path, "wb") as f:
                    for chunk in decrypted_chunks: f.write(chunk)

                print(f"\n✅ DOWNLOAD THÀNH CÔNG!")
                print(f"⏱  Thời gian: {time.perf_counter() - start_time:.4f} giây")
            except Exception as e:
                traceback.print_exc()

        elif choice == "3":
            for f in list_files(): print(f"  • {f}")

        elif choice == "4":
            break

if __name__ == "__main__":
    main()