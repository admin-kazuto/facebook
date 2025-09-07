# -*- coding: utf-8 -*-

# Bước 1: Import CẢ HAI file pb2.
# Thứ tự import rất quan trọng! common phải được import trước.
import common_pb2
import msg_application_pb2 
import google.protobuf.message

# Bước 2: Đọc file decrypt.bin
try:
    with open('decrypt.bin', 'rb') as f:
        binary_data = f.read()
except FileNotFoundError:
    print("Lỗi: Không tìm thấy file 'decrypt.bin'.")
    exit()

# Bước 3: Đặt tên message cần thử là "Message" từ msg_application.proto
MESSAGE_TYPE_TO_TRY = "Message" 
print("--------------------------------------------------")
print(f"Đang thử giải mã bằng schema: {MESSAGE_TYPE_TO_TRY} (từ msg_application.proto)")

try:
    # Lấy lớp (class) 'Message' từ module msg_application_pb2
    MessageClass = getattr(msg_application_pb2, MESSAGE_TYPE_TO_TRY)
    
    # Tạo một đối tượng của lớp đó
    parsed_message = MessageClass()

    # Thử giải mã
    parsed_message.ParseFromString(binary_data)
    
    # Nếu thành công
    print(">>> GIẢI MÃ THÀNH CÔNG! <<<")
    print("Đây là cấu trúc đầy đủ của tin nhắn:")
    print(parsed_message)

except AttributeError:
    print(f"--- LỖI SCRIPT ---")
    print(f"Không tìm thấy message có tên '{MESSAGE_TYPE_TO_TRY}' trong file msg_application_pb2.py.")

except google.protobuf.message.DecodeError as e:
    # Nếu thất bại
    print("--- GIẢI MÃ THẤT BẠI ---")
    print(f"Lỗi: {e}")
    print(f"Dữ liệu không khớp với schema '{MESSAGE_TYPE_TO_TRY}'.")