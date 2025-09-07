# --- File: login.py ---

import re
import time
import base64
import json
from urllib.parse import urljoin, parse_qs, urlparse
from curl_cffi import requests as curl_requests
import pyotp
from bs4 import BeautifulSoup
import nacl.utils
from nacl.public import PublicKey, SealedBox
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# ==============================================================================
# LỚP MÃ HÓA MẬT KHẨU
# ==============================================================================
class FacebookWebPasswordHasher:
    def __init__(self, login_page_html: str):
        self.version = 5; self.iv = bytes(12)
        self.key_id, self.public_key = self._get_public_key_from_html(login_page_html)
    def _get_public_key_from_html(self, html: str) -> tuple[int, str]:
        print("   - Đang trích xuất Public Key và Key ID...")
        pub_key_match = re.search(r'publicKey":"([^"]+)"', html); key_id_match = re.search(r'keyId":(\d+)', html)
        if pub_key_match and key_id_match:
            key_id = int(key_id_match.group(1)); public_key = pub_key_match.group(1)
            print(f"     -> Tìm thấy Key ID: {key_id}, Public Key: {public_key[:30]}...")
            return key_id, public_key
        raise RuntimeError("Không tìm thấy public key hoặc keyId.")
    def _seal_key(self, key: bytes) -> bytes:
        return SealedBox(PublicKey(bytes.fromhex(self.public_key))).encrypt(key)
    def hash(self, password: str) -> str:
        print("   - Đang mã hóa mật khẩu..."); timestamp = str(int(time.time())); aes_key = nacl.utils.random(32)
        aad = timestamp.encode(); plaintext = password.encode()
        encrypted_pass = AESGCM(aes_key).encrypt(self.iv, plaintext, aad)
        tag = encrypted_pass[-16:]; ciphertext = encrypted_pass[:-16]; sealed_key = self._seal_key(aes_key)
        payload = bytearray([1, self.key_id]); payload.extend(len(sealed_key).to_bytes(2, 'little'))
        payload.extend(sealed_key); payload.extend(tag); payload.extend(ciphertext)
        encoded = base64.b64encode(payload).decode(); return f"#PWD_BROWSER:{self.version}:{timestamp}:{encoded}"

# ==============================================================================
# LỚP ĐIỀU KHIỂN ĐĂNG NHẬP
# ==============================================================================
class FacebookWebLogin:
    def __init__(self, username: str, password: str, two2fa_secret: str):
        self.username = username; self.password = password; self.two2fa_secret = two2fa_secret
        self.session = curl_requests.Session(impersonate="chrome120", allow_redirects=True)
        self.session.headers.update({'accept-language': 'en-US,en;q=0.9'})

    def _extract_form_data(self, soup, response, form_selector):
        form = soup.select_one(form_selector)
        if not form: return None, None
        payload = {i.get("name"): i.get("value", "") for i in form.find_all("input") if i.get("name")}
        action_url = urljoin(response.url, form.get("action"))
        return payload, action_url

    def login(self) -> dict | None:
        try:
            print("🔄 BƯỚC 1: Tải trang đăng nhập...")
            response = self.session.get("https://www.facebook.com/")
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            
            login_payload, dynamic_login_post_url = self._extract_form_data(soup, response, 'form[data-testid="royal_login_form"]')
            if not login_payload: raise RuntimeError("Không thể tìm thấy form đăng nhập.")
            
            print("\n🔄 BƯỚC 2: Mã hóa mật khẩu...")
            hasher = FacebookWebPasswordHasher(response.text)
            login_payload["email"] = self.username
            login_payload["pass"] = hasher.hash(self.password)

            print("\n🔄 BƯỚC 3: Gửi thông tin đăng nhập...")
            response = self.session.post(dynamic_login_post_url, data=login_payload)
            response.raise_for_status()

            if "checkpoint" in response.url:
                print("\n🔄 BƯỚC 4: Bị chuyển đến trang Checkpoint, bắt đầu xử lý...")
                
                for step in range(5):
                    print(f"   - Bước Checkpoint {step + 1}...")
                    soup = BeautifulSoup(response.text, "html.parser")

                    if soup.select_one('input[name="approvals_code"]'):
                        print("     -> Phát hiện trang nhập mã 2FA. Chuẩn bị gửi yêu cầu GraphQL...")
                        
                        # Thu thập lại tất cả các token cần thiết từ trang hiện tại
                        common_payload, _ = self._extract_form_data(soup, response, "#checkpoint_form")
                        parsed_url = urlparse(response.url)
                        encrypted_context = parse_qs(parsed_url.query)['encrypted_context'][0]
                        
                        totp_code = pyotp.TOTP(self.two2fa_secret.replace(" ", "").upper()).now()
                        print(f"     -> Đã tạo mã 2FA: {totp_code}")
                        
                        # Xây dựng payload GraphQL chính xác
                        graphql_variables = {
                            "code": {"sensitive_string_value": totp_code},
                            "method": "TOTP", "flow": "TWO_FACTOR_LOGIN",
                            "encryptedContext": encrypted_context,
                            "maskedContactPoint": None, "next_uri": None
                        }
                        
                        graphql_payload = {
                            "fb_dtsg": common_payload.get("fb_dtsg"),
                            "jazoest": common_payload.get("jazoest"),
                            "lsd": common_payload.get("lsd"),
                            "fb_api_caller_class": "RelayModern",
                            "fb_api_req_friendly_name": "useTwoFactorLoginValidateCodeMutation",
                            "variables": json.dumps(graphql_variables),
                            "server_timestamps": "true",
                            "doc_id": "9527647890665779"
                        }
                        
                        print("     -> Gửi yêu cầu GraphQL để xác thực mã...")
                        self.session.post("https://www.facebook.com/api/graphql/", data=graphql_payload)
                        break 

                    elif soup.find("input", {"value": "auth_app"}):
                        print("     -> Phát hiện trang chọn phương thức. Đang chọn 'Authentication App'...")
                        payload, url = self._extract_form_data(soup, response, "#checkpoint_form")
                        payload["factor_id"] = "auth_app"
                        submit_button = soup.select_one('#checkpoint_form button[type="submit"]')
                        if submit_button and submit_button.get("name"): payload[submit_button.get("name")] = submit_button.get("value", "")
                        response = self.session.post(url, data=payload)
                    
                    elif soup.select_one('form[action*="phase=another_way"]'):
                        print("     -> Phát hiện trang 'Phê duyệt'. Đang nhấn 'Try Another Way'...")
                        payload, url = self._extract_form_data(soup, response, 'form[action*="phase=another_way"]')
                        submit_button = soup.select_one('form[action*="phase=another_way"] button[type="submit"]')
                        if submit_button and submit_button.get("name"): payload[submit_button.get("name")] = submit_button.get("value", "")
                        response = self.session.post(url, data=payload)
                    else:
                        raise RuntimeError("Không nhận dạng được trang Checkpoint.")
            
            if "c_user" in self.session.cookies:
                print("\n✅ Đăng nhập thành công!")
                return self.session.cookies.get_dict()
            else:
                raise RuntimeError("Đăng nhập thất bại.")
        except Exception as e:
            print(f"\n❌ ĐÃ XẢY RA LỖI: {e}")
            return None

if __name__ == "__main__":
    YOUR_USERNAME = "kaiyaba1603@gmail.com"
    YOUR_PASSWORD = "tuan1603"
    YOUR_2FA_SECRET_KEY = "DI3BBNMO7CSMYKKQKOAU4GENIH3IMK3Q"
    
    web_login = FacebookWebLogin(
        username=YOUR_USERNAME,
        password=YOUR_PASSWORD,
        two2fa_secret=YOUR_2FA_SECRET_KEY
    )
    cookies = web_login.login()

    if cookies:
        print("\n🎉 LẤY COOKIES THÀNH CÔNG! 🎉")
        print("----------------------------------------------")
        cookie_string = "; ".join([f"{key}={value}" for key, value in cookies.items()])
        print(cookie_string)
        print("----------------------------------------------")