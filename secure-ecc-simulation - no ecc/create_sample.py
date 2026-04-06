# create_sample.py - Tạo file dữ liệu 5MB để test hệ thống
import os

def create_test_file(size_mb=5, filename="test_5MB.txt"):
    target_bytes = size_mb * 1024 * 1024  # 5 MB
    
    # Danh sách nội dung để file trông "thật" hơn
    sentences = [
        "Hệ thống lưu trữ đám mây an toàn sử dụng thuật toán ECC.\n",
        "Mã hóa dữ liệu trước khi tải lên giúp bảo vệ quyền riêng tư.\n",
        "Thuật toán SECP384R1 cung cấp mức độ bảo mật tương đương RSA-7680.\n",
        "Phân mảnh tệp tin (File Fragmentation) giúp tăng cường tính bảo mật.\n",
        "Cơ chế mã hóa lai (Hybrid Encryption) kết hợp giữa ECC và AES-256 GCM.\n",
        "Dữ liệu được chia nhỏ thành các mảnh 1MB và lưu trữ trên Cloud.\n",
        "Kiểm tra tính toàn vẹn của dữ liệu thông qua mã băm SHA-256.\n",
        "So sánh hiệu năng giữa ECC và RSA trong môi trường thực tế.\n",
        "Kết quả thực nghiệm cho thấy ECC tốn ít tài nguyên CPU và RAM hơn.\n",
        "Đảm bảo an toàn thông tin trong kỷ nguyên chuyển đổi số.\n"
    ]
    
    upload_dir = "uploads"
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
    
    file_path = os.path.join(upload_dir, filename)
    
    print(f"🔄 Đang tạo file {size_mb} MB: {filename}...")
    
    with open(file_path, "w", encoding="utf-8") as f:
        written_bytes = 0
        counter = 0
        while written_bytes < target_bytes:
            # Lấy lần lượt các câu trong danh sách
            line = sentences[counter % len(sentences)]
            line_encoded = line.encode('utf-8')
            
            # Kiểm tra nếu ghi câu tiếp theo bị quá dung lượng thì dừng
            if written_bytes + len(line_encoded) > target_bytes:
                break
                
            f.write(line)
            written_bytes += len(line_encoded)
            counter += 1
    
    actual_size = os.path.getsize(file_path) / (1024 * 1024)
    print(f"\n✅ TẠO FILE THÀNH CÔNG!")
    print(f"   Tên file            : {filename}")
    print(f"   Kích thước mong muốn: {size_mb} MB")
    print(f"   Kích thước thực tế  : {actual_size:.2f} MB")
    print(f"   Đường dẫn           : {file_path}\n")

if __name__ == "__main__":
    # Gọi hàm tạo file 5MB
    create_test_file(size_mb=5, filename="test_5MB.txt")