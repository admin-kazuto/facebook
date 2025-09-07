# --- File: Login_cookie.py ---

import re
from curl_cffi import requests as curl_requests

class FacebookCustomLogin:
    """
    Lớp này dùng curl_cffi để thiết lập session với cookie và lấy các mã bảo mật (tokens)
    cần thiết. Nó không trả về session, chỉ trả về các token đã được trích xuất.
    """
    def __init__(self, cookie):
        if not cookie:
            raise ValueError("Cookie không được để trống!")
        
        self.cookie = cookie
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        
        # Tạo session và giả lập trình duyệt Chrome
        self.session = curl_requests.Session(impersonate="chrome110")
        
        # Gắn cookie vào header của session
        self.session.headers.update({
            'accept-language': 'vi-VN,vi;q=0.9',
            'user-agent': self.user_agent,
            'Cookie': self.cookie # Cookie được gắn trực tiếp vào header
        })
        self.tokens = {} # Dùng để lưu trữ các token
        
    def _find_token(self, text, patterns):
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        return None

    def login_and_get_tokens(self) -> dict | None:

        print("🔄 BƯỚC 1: Sử dụng Login Tùy Chỉnh (curl_cffi) để lấy mã bảo mật...")
        try:
            response = self.session.get("https://www.facebook.com/me", timeout=30)
            response.raise_for_status() # Kiểm tra lỗi HTTP
            html_content = response.text
               
            if 'login' in str(response.url).lower():
                 raise Exception("Cookie không hợp lệ hoặc đã hết hạn.")
            print("   - Đăng nhập bằng cookie thành công.")

            c_user_match = re.search(r'c_user=(\d+)', self.cookie)
            if not c_user_match: raise Exception("Không tìm thấy c_user trong cookie.")
            self.tokens['user_id'] = c_user_match.group(1)
            
            dtsg_patterns = [r'name="fb_dtsg" value="([^"]+)"', r'"DTSGInitialData",\[\],{"token":"([^"]+)"', r'"token":"([^"]+)"']
            revision_patterns = [r'"client_revision":(\d+)', r'"revision":(\d+)']

            self.tokens['fb_dtsg'] = self._find_token(html_content, dtsg_patterns)
            self.tokens['revision'] = self._find_token(html_content, revision_patterns)
            # Facebook host (có thể lấy từ URL hoặc hardcode)
            self.tokens['host'] = "www.facebook.com"

            missing_tokens = [token for token in ['user_id', 'fb_dtsg', 'revision', 'host'] if not self.tokens.get(token)]
            if missing_tokens:
                raise Exception(f"Không thể lấy đủ mã bảo mật. Thiếu: {', '.join(missing_tokens)}.")

            print(f"✅ Lấy mã bảo mật thành công! User ID: {self.tokens['user_id']}")
            return self.tokens

        except Exception as e:
            print(f"❌ Lỗi nghiêm trọng khi lấy mã bảo mật: {e}")
            return None
        finally:
            self.session.close() # Đảm bảo session của curl_cffi được đóng