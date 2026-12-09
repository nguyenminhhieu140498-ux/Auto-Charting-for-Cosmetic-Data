# Chạy ứng dụng sau khi tải ZIP từ GitHub

## Yêu cầu

- Cài Python **3.10 trở lên** và bật tùy chọn thêm Python vào `PATH` khi cài trên Windows.
- Cần kết nối Internet ở lần chạy đầu để tải các thư viện. Ứng dụng đồ họa cần môi trường desktop có giao diện; không chạy trực tiếp trong terminal/headless server.

Không thể cam kết ứng dụng chạy trên *mọi* phiên bản Python: các phiên bản quá cũ không hỗ trợ cú pháp mà ứng dụng sử dụng, và các thư viện giao diện/dữ liệu có thể chưa hỗ trợ phiên bản Python mới nhất. Trình chạy dưới đây hỗ trợ Python 3.10+ và để `pip` chọn phiên bản thư viện tương thích với Python hiện có.

## Các bước

1. Tải ZIP từ trang GitHub, giải nén.
2. Mở Terminal/PowerShell trong thư mục vừa giải nén (thư mục có `run_app.py`).
3. Chạy một lệnh:

**Windows (PowerShell hoặc Command Prompt):**

```powershell
python run_app.py
```

Nếu lệnh `python` không nhận diện, thử:

```powershell
py -3 run_app.py
```

**macOS / Linux:**

```bash
python3 run_app.py
```

Lần đầu, script tự tạo môi trường `.venv`, cài các thư viện cần thiết rồi mở ứng dụng. Các lần sau chạy lại đúng lệnh trên. Không cần tự tạo môi trường ảo hoặc cài thư viện bằng tay. Nếu có lỗi tải thư viện, kiểm tra Internet rồi chạy lại.
