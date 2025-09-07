import math
import base64
from collections import Counter

def calculate_entropy(data: bytes) -> float:
    """
    Tính toán entropy Shannon của một chuỗi byte.
    Giá trị entropy cho dữ liệu 8-bit sẽ nằm trong khoảng từ 0 đến 8.
    """
    if not data:
        return 0.0
    
    # Đếm số lần xuất hiện của mỗi giá trị byte (từ 0 đến 255)
    counts = Counter(data)
    
    # Tổng số byte trong dữ liệu
    data_len = len(data)
    
    # Tính toán entropy
    entropy = 0.0
    for count in counts.values():
        # Xác suất xuất hiện của byte này
        p_x = count / data_len
        if p_x > 0:
            entropy -= p_x * math.log2(p_x)
    
    return entropy

# --- Chương trình chính ---
if __name__ == "__main__":
    try:
        with open("dataTest.txt", "r") as f:
            base64_content = f.read().strip()
        binary_data = base64.b64decode(base64_content)
        
        entropy_value = calculate_entropy(binary_data)
        
        print(f"Phân tích file dataTest.txt ({len(binary_data)} bytes).")
        print("="*40)
        print(f"ENTROPY (MỨC ĐỘ NGẪU NHIÊN): {entropy_value:.4f} / 8.0")
        print("="*40)
        
        print("\n--- Diễn giải kết quả ---")
        if entropy_value > 7.5:
            print(">>> KẾT LUẬN: Entropy RẤT CAO.")
            print("    Dữ liệu có khả năng rất cao đã bị NÉN hiệu quả hoặc MÃ HÓA MẠNH (ví dụ: AES).")
            print("    Nếu là mã hóa mạnh, việc giải mã gần như bất khả thi nếu không có key.")
        elif entropy_value > 6.0:
            print(">>> KẾT LUẬN: Entropy KHÁ CAO.")
            print("    Có thể là mã hóa yếu, dữ liệu văn bản đã nén, hoặc một định dạng file nhị phân phức tạp.")
        else:
            print(">>> KẾT LUẬN: Entropy THẤP hoặc TRUNG BÌNH.")
            print("    Dữ liệu có khả năng KHÔNG bị nén hoặc mã hóa mạnh.")
            print("    Khả năng cao nhất là nó sử dụng MÃ HÓA ĐƠN GIẢN (như XOR) hoặc có một cấu trúc lặp lại.")
            print("    Bước tiếp theo nếu rơi vào trường hợp này là dùng Hex Editor để tìm các mẫu lặp lại.")

    except Exception as e:
        print(f"Đã xảy ra lỗi: {e}")