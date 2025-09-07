import sys
from curl_cffi import requests as curl_requests

# -------------------- VUI LÒNG DÁN COOKIE CỦA BẠN VÀO ĐÂY --------------------
# Lấy giá trị cookie từ trình duyệt của bạn (xem hướng dẫn bên dưới)
cookie_string = "sb=2HqQaOSUA876eB2Bea5JYKyo; datr=2HqQaBrfUNJRyYuehiJ7aL-8; ps_l=1; ps_n=1; c_user=100027493113100; dpr=1.125; xs=2%3AVUp1XeGI2QjWDQ%3A2%3A1755656404%3A-1%3A-1%3A%3AAcUQfG3j4ZiJJDX-ZP0qLogh4QwbJGZxawJsyeuUiedM; fr=15lqJWOZ4m3RxeKjA.AWebwIfOnVJQIPOIBTGz_PzS83xhYsYkXCoGszEky3VLjA_LKSg.BouO5T..AAA.0.0.BouPVD.AWcx75E5RBo4dWfa9oSG3uEzc74; presence=C%7B%22t3%22%3A%5B%7B%22o%22%3A0%2C%22i%22%3A%22sc.785768277257095%22%7D%5D%2C%22utc3%22%3A1756952819716%2C%22v%22%3A1%7D; wd=780x772"
# ---------------------------------------------------------------------------

# URL của trang cá nhân bạn muốn truy cập
profile_url = "https://www.facebook.com/100069645502749"

# Tên tệp HTML sẽ được lưu
output_filename = "facebook_profile_logged_in.html"

# --- Kiểm tra đầu vào ---
if "PASTE_YOUR_FULL_FACEBOOK_COOKIE_STRING_HERE" in cookie_string or not cookie_string:
    print("❌ Lỗi: Bạn chưa cung cấp cookie. Vui lòng mở file code và dán cookie vào biến 'cookie_string'.")
    sys.exit() # Dừng chương trình nếu chưa có cookie

# --- Bắt đầu quá trình ---
session = None
try:
    print("🔄 Đang tạo session và giả lập trình duyệt Chrome (sử dụng curl_cffi)...")
    # Tạo một session, impersonate='chrome110' giả dạng thành trình duyệt Chrome 110
    # Điều này rất quan trọng để vượt qua hệ thống bảo vệ của Facebook
    session = curl_requests.Session(impersonate="chrome110", timeout=30)

    # Cập nhật headers cho session, quan trọng nhất là 'Cookie'
    session.headers.update({
        'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
        'accept-language': 'vi-VN,vi;q=0.9',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
        'Cookie': cookie_string
    })

    print(f"🚀 Đang gửi yêu cầu đến trang cá nhân: {profile_url}")
    response = session.get(profile_url)

    # Kiểm tra xem yêu cầu có thành công không
    response.raise_for_status()

    # Kiểm tra dấu hiệu bị chuyển hướng về trang đăng nhập
    if 'login' in str(response.url).lower() or "checkpoint" in str(response.url).lower():
        print("❌ Lỗi: Cookie không hợp lệ hoặc đã hết hạn. Facebook đã chuyển hướng đến trang đăng nhập/checkpoint.")
        # Vẫn lưu file để bạn có thể xem trang đăng nhập mà Facebook trả về
        with open(output_filename, 'w', encoding='utf-8') as file:
            file.write(response.text)
        print(f"   - Nội dung trang đăng nhập đã được lưu vào file '{output_filename}' để kiểm tra.")
    else:
        # Nếu thành công, ghi nội dung vào file
        with open(output_filename, 'w', encoding='utf-8') as file:
            file.write(response.text)
        print("-" * 20)
        print(f"✅ Thành công! Mã HTML của trang cá nhân (khi đã đăng nhập) đã được lưu vào tệp '{output_filename}'.")
        print("   Bạn có thể mở tệp này bằng trình duyệt để xem nội dung đầy đủ.")

except Exception as e:
    print(f"❌ Đã xảy ra lỗi nghiêm trọng: {e}")

finally:
    # Đảm bảo session luôn được đóng
    if session:
        session.close()