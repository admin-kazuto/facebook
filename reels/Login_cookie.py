import json
import time
import re
import os
from urllib.parse import urlencode
from curl_cffi import requests as curl_requests

class FacebookCookieLogin:
    """
    Lớp này dùng để thiết lập session với cookie và lấy các mã bảo mật (tokens)
    cần thiết cho các yêu cầu API tiếp theo.
    """
    def __init__(self, cookie):
        if not cookie:
            raise ValueError("Cookie không được để trống!")
        
        self.cookie = cookie
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36"
        
        # Tạo session và giả lập trình duyệt Chrome
        self.session = curl_requests.Session(impersonate="chrome110")
        
        # Gắn cookie vào header của session
        self.session.headers.update({
            'accept-language': 'vi-VN,vi;q=0.9',
            'user-agent': self.user_agent,
            'Cookie': self.cookie
        })
        self.params = {}

    def _find_token(self, text, patterns):
        """Hàm trợ giúp để tìm kiếm mã bảo mật trong nội dung HTML."""
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        return None

    def login_and_get_tokens(self):
        """
        Xác thực cookie bằng cách truy cập trang /me và trích xuất các token.
        """
        print("🔄 BƯỚC 1: Lấy mã bảo mật và xác thực đăng nhập...")
        try:
            response = self.session.get("https://www.facebook.com/me", timeout=20)
            response.raise_for_status()
            html_content = response.text
               
            if 'login' in str(response.url).lower():
                 raise Exception("Cookie không hợp lệ hoặc đã hết hạn.")
            print("   - Đăng nhập bằng cookie thành công.")

            c_user_match = re.search(r'c_user=(\d+)', self.cookie)
            if not c_user_match: raise Exception("Không tìm thấy c_user trong cookie.")
            self.params['__user'] = c_user_match.group(1)
            self.params['av'] = self.params['__user']
            
            dtsg_patterns = [r'name="fb_dtsg" value="([^"]+)"', r'"DTSGInitialData",\[\],{"token":"([^"]+)"', r'"token":"([^"]+)"']
            jazoest_patterns = [r'name="jazoest" value="(\d+)"', r'"jazoest" value="(\d+)"', r'jazoest=(\d+)']
            lsd_patterns = [r'"LSD",\[\],{"token":"([^"]+)"']

            self.params['fb_dtsg'] = self._find_token(html_content, dtsg_patterns)
            self.params['jazoest'] = self._find_token(html_content, jazoest_patterns)
            self.params['lsd'] = self._find_token(html_content, lsd_patterns)

            # Kiểm tra xem các token quan trọng có thiếu không
            missing_tokens = [token for token in ['fb_dtsg', 'jazoest'] if not self.params.get(token)]
            if missing_tokens:
                raise Exception(f"Không thể lấy đủ mã bảo mật. Thiếu: {', '.join(missing_tokens)}.")

            print(f"✅ Lấy mã bảo mật thành công! User ID: {self.params['__user']}")
            return self.params
        except Exception as e:
            print(f"❌ Lỗi nghiêm trọng khi lấy mã bảo mật: {e}")
            return None

# --- Ví dụ sử dụng ---
# if __name__ == "__main__":
#     # Thay thế bằng cookie thực tế của bạn
#     MY_COOKIE = "c_user=100090964675864; datr=NkeIaKCMoUJsraOmqu1pbJDn; dpr=1.25; fr=1OfWgsP80K2KsVTnq.AWejHqPTQGwyoLuGWw8Cb3MH4ZIQLaaiBw10eqKbYUaxHWdbKYE.BoitK6..AAA.0.0.BoitMo.AWcvNVlrrmPcUiCm0tgb0PdLzOE; locale=vi_VN; presence=C%7B%22t3%22%3A%5B%5D%2C%22utc3%22%3A1753928491366%2C%22v%22%3A1%7D; ps_l=1; ps_n=1; sb=W_J6aF-cqbqjMvg9UF83sbB7; wd=1041x945; xs=45%3AdEUi7a4-DeSXLw%3A2%3A1753928480%3A-1%3A-1;"

#     login_manager = FacebookCookieLogin(MY_COOKIE)
#     tokens = login_manager.login_and_get_tokens()

#     if tokens:
#         print("\n--- Kết quả Đăng nhập ---")
#         print(f"User ID: {tokens.get('__user')}")
#         print(f"fb_dtsg: {tokens.get('fb_dtsg')}")
#         print(f"jazoest: {tokens.get('jazoest')}")
#         print(f"lsd: {tokens.get('lsd')}")
#     else:
#         print("\nĐăng nhập thất bại.")