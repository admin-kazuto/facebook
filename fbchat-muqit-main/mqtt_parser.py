# --- File: mqtt_parser.py ---
# Một công cụ đơn giản để phân tích byte đầu tiên của một gói tin MQTT.

import sys

# Định nghĩa các loại gói tin MQTT dựa trên 4 bit đầu tiên
MQTT_PACKET_TYPES = {
    1: "CONNECT - Client yêu cầu kết nối",
    2: "CONNACK - Server xác nhận kết nối",
    3: "PUBLISH - Gửi tin nhắn",
    4: "PUBACK - Xác nhận đã nhận tin nhắn PUBLISH",
    5: "PUBREC - Xác nhận đã nhận (bước 1 của QoS 2)",
    6: "PUBREL - Yêu cầu giải phóng tin nhắn (bước 2 của QoS 2)",
    7: "PUBCOMP - Hoàn tất việc nhận (bước 3 của QoS 2)",
    8: "SUBSCRIBE - Client đăng ký nhận tin",
    9: "SUBACK - Server xác nhận đăng ký",
    10: "UNSUBSCRIBE - Client hủy đăng ký",
    11: "UNSUBACK - Server xác nhận hủy đăng ký",
    12: "PINGREQ - Client gửi Ping",
    13: "PINGRESP - Server phản hồi Ping",
    14: "DISCONNECT - Client thông báo ngắt kết nối",
}

def parse_mqtt_packet(data: bytes):
    """Phân tích một gói tin MQTT và in ra thông tin cơ bản."""
    if not data:
        print("Lỗi: Dữ liệu trống.")
        return

    # Lấy byte đầu tiên (Fixed Header)
    fixed_header = data[0]
    
    # Lấy 4 bit đầu tiên để xác định loại gói tin
    # (fixed_header & 0b11110000) -> giữ lại 4 bit đầu, xóa 4 bit sau
    # >> 4 -> dịch sang phải 4 bit
    packet_type_code = (fixed_header & 0b11110000) >> 4
    
    packet_type_name = MQTT_PACKET_TYPES.get(packet_type_code, "Không xác định")

    print("--- KẾT QUẢ PHÂN TÍCH ---")
    print(f"Dữ liệu (hex): {data.hex()}")
    print(f"Byte đầu tiên (Fixed Header): {hex(fixed_header)}")
    print(f"Mã loại gói tin: {packet_type_code}")
    print(f"=> Đây là gói tin: {packet_type_name}")

    if len(data) > 1:
        # Trong các gói tin đơn giản, byte thứ 2 là độ dài còn lại
        remaining_length = data[1]
        print(f"Độ dài còn lại của gói tin: {remaining_length} bytes")

def main():
    # --- BẠN CÓ THỂ THAY ĐỔI DỮ LIỆU Ở ĐÂY ĐỂ THỬ NGHIỆM ---
    
    # Giả định 1: Gói 4 byte bạn nhận được là một gói CONNACK thành công
    # 0x20 = CONNACK, 0x02 = độ dài 2 byte, 0x00 0x00 = session present & success
    example_connack = b'\x20\x02\x00\x00'
    
    # Giả định 2: Gói tin bạn nhận được là phản hồi cho PING
    # 0xD0 = PINGRESP, 0x00 = độ dài 0 byte
    example_pingresp = b'\xD0\x00'

    # Lấy dữ liệu từ command line hoặc dùng ví dụ
    if len(sys.argv) > 1:
        try:
            input_data = bytes.fromhex(sys.argv[1])
            print(f"Đang phân tích dữ liệu từ input: {sys.argv[1]}")
            parse_mqtt_packet(input_data)
        except ValueError:
            print(f"Lỗi: Chuỗi hex không hợp lệ '{sys.argv[1]}'")
    else:
        print("Đang phân tích dữ liệu ví dụ (CONNACK):")
        parse_mqtt_packet(example_connack)
        print("\n" + "-"*30 + "\n")
        print("Đang phân tích dữ liệu ví dụ (PINGRESP):")
        parse_mqtt_packet(example_pingresp)

if __name__ == "__main__":
    main()