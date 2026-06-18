# ☁️🔐 Bộ Mô phỏng Cloud Storage & Quản lý Phân quyền IAM

Ứng dụng giả lập môi trường **Cloud Object Storage (S3-compatible)** hoàn toàn cục bộ sử dụng **MinIO** và **Docker**, kết hợp giao diện quản lý phân quyền IAM (Identity and Access Management) trực quan bằng Streamlit. Mục tiêu là giúp học viên và kỹ thuật viên IT hiểu rõ các khái niệm Cloud Storage và bảo mật phân quyền mà không cần tài khoản Cloud thật.

---

## 🌟 Tính năng chính

*   **MinIO Local S3 Server**: Chạy một server Object Storage tương thích với AWS S3 API hoàn toàn trên máy cá nhân qua Docker.
*   **Quản lý Bucket & Object**: Tạo/Xóa bucket, upload/download file trực tiếp từ giao diện web Streamlit.
*   **Phân quyền IAM theo vai trò**: Mô phỏng 3 cấp độ quyền: `Admin` (toàn quyền), `Developer` (đọc/ghi), `ReadOnly` (chỉ xem). Thử nghiệm vi phạm quyền để hiểu cách IAM Policy hoạt động.
*   **Trình xem IAM Policy JSON**: Hiển thị cấu trúc JSON của từng chính sách bảo mật theo chuẩn AWS IAM.
*   **Giao diện Song ngữ**: Hỗ trợ tiếng Anh và tiếng Việt.

---

## 🛠️ Yêu cầu Cài đặt

*   [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows/Linux/macOS)
*   Python 3.9+
*   pip

---

## 🚀 Hướng dẫn Khởi chạy

### Bước 1: Khởi động MinIO Server (Cloud Storage cục bộ)
```bash
docker compose up -d
```
MinIO Console sẽ mở tại: `http://localhost:9001` (user: `minioadmin` / pass: `minioadmin123`)

### Bước 2: Cài đặt thư viện Python
```bash
pip install -r requirements.txt
```

### Bước 3: Khởi chạy giao diện quản lý IAM
```bash
streamlit run app.py
```
Ứng dụng sẽ mở tại: `http://localhost:8501`

---

## 📁 Cấu trúc Dự án

```
14_cloud_storage_iam_simulator/
├── app.py                    # Giao diện Streamlit chính
├── storage_manager.py        # Module kết nối MinIO qua boto3
├── iam_policies/             # Thư mục chứa các file JSON chính sách IAM mẫu
│   ├── admin_policy.json
│   ├── developer_policy.json
│   └── readonly_policy.json
├── docker-compose.yml        # Cấu hình MinIO server
├── requirements.txt
├── README.md
└── README_VI.md
```
