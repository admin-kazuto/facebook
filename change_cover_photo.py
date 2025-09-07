import json
import time
import re
import os
import uuid
import random
from tkinter import Tk, filedialog
from urllib.parse import urlencode
from curl_cffi import requests as curl_requests

class FacebookClient:
    def __init__(self, cookie):
        if not cookie:
            raise ValueError("Cookie không được để trống!")
        
        self.initial_cookie = cookie
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36"
        
        self.session = curl_requests.Session(impersonate="chrome110")
        
        self.session.headers.update({
            'accept-language': 'vi-VN,vi;q=0.9',
            'user-agent': self.user_agent,
            'Cookie': self.initial_cookie
        })
        self.params = {}

    def _find_token(self, text, patterns):
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        return None

    def login_and_get_tokens(self):
        print("🔄 BƯỚC 1: Lấy mã bảo mật và xác thực đăng nhập...")
        try:
            response = self.session.get("https://www.facebook.com/me", timeout=20)
            response.raise_for_status()
            html_content = response.text
               
            if 'login' in str(response.url).lower():
                 raise Exception("Cookie không hợp lệ hoặc đã hết hạn.")
            print("   - Đăng nhập bằng cookie thành công.")

            c_user_match = re.search(r'c_user=(\d+)', self.initial_cookie)
            if not c_user_match: raise Exception("Không tìm thấy c_user trong cookie.")
            self.params['__user'] = c_user_match.group(1)
            self.params['av'] = self.params['__user']
            
            dtsg_patterns = [r'name="fb_dtsg" value="([^"]+)"', r'"DTSGInitialData",\[\],{"token":"([^"]+)"', r'"token":"([^"]+)"']
            jazoest_patterns = [r'name="jazoest" value="(\d+)"', r'"jazoest" value="(\d+)"', r'jazoest=(\d+)']
            lsd_patterns = [r'"LSD",\[\],{"token":"([^"]+)"']

            self.params['fb_dtsg'] = self._find_token(html_content, dtsg_patterns)
            self.params['jazoest'] = self._find_token(html_content, jazoest_patterns)
            self.params['lsd'] = self._find_token(html_content, lsd_patterns)

            missing_tokens = [token for token in ['fb_dtsg', 'jazoest'] if not self.params.get(token)]
            if missing_tokens:
                raise Exception(f"Không thể lấy đủ mã bảo mật. Thiếu: {', '.join(missing_tokens)}.")

            print(f"✅ Lấy mã bảo mật thành công! User ID: {self.params['__user']}")
            return True
        except Exception as e:
            print(f"❌ Lỗi nghiêm trọng khi lấy mã bảo mật: {e}")
            return False

    def _upload_photo_for_cover(self, image_path):
        print("\n🔄 BƯỚC 2A: Tải ảnh bìa lên máy chủ...")
        url_params = {
            'profile_id': self.params['__user'], 'photo_source': 57,
            'av': self.params['av'], '__user': self.params['__user'], '__a': 1,
        }
        upload_url = f"https://www.facebook.com/profile/picture/upload/?{urlencode(url_params)}"
        form_data_text = { 'fb_dtsg': self.params['fb_dtsg'], 'jazoest': self.params['jazoest'], }
        boundary = '----WebKitFormBoundary' + str(uuid.uuid4()).replace('-', '')
        body = []
        for name, value in form_data_text.items():
            body.extend([f'--{boundary}'.encode('utf-8'), f'Content-Disposition: form-data; name="{name}"'.encode('utf-8'), b'', str(value).encode('utf-8')])
        try:
            with open(image_path, 'rb') as image_file:
                file_content = image_file.read()
                filename = os.path.basename(image_path)
                body.extend([f'--{boundary}'.encode('utf-8'), f'Content-Disposition: form-data; name="photo"; filename="{filename}"'.encode('utf-8'), b'Content-Type: image/jpeg', b'', file_content])
            body.append(f'--{boundary}--'.encode('utf-8'))
            final_body = b'\r\n'.join(body)
            upload_headers = self.session.headers.copy()
            upload_headers.update({'accept': '*/*', 'origin': 'https://www.facebook.com', 'referer': f'https://www.facebook.com/profile.php?id={self.params["__user"]}', 'Content-Type': f'multipart/form-data; boundary={boundary}',})
            print(f"   - Đang gửi file...")
            response = self.session.post(upload_url, data=final_body, headers=upload_headers, timeout=60)
            response.raise_for_status()
            data = json.loads(response.text.lstrip('for (;;);'))
            if data.get("error"): raise Exception(f"Facebook trả về lỗi: {data.get('errorSummary', 'Không có chi tiết')}")
            photo_id = data.get('payload', {}).get('fbid')
            if not photo_id: raise ValueError("Không tìm thấy ID ảnh (fbid) trong phản hồi sau khi upload.")
            print(f"✅ Tải ảnh lên thành công! ID ảnh: {photo_id}")
            return photo_id
        except Exception as e:
            print(f"❌ Lỗi trong quá trình upload: {e}")
            if 'response' in locals(): print(f"   - Phản hồi từ server: {response.text[:300]}...")
            return None

    def _set_cover_photo(self, photo_id):
        print("\n🔄 BƯỚC 2B: Gửi yêu cầu đặt ảnh làm ảnh bìa...")
        
        variables = {
            "input": {
                "attribution_id_v2": f"ProfileCometTimelineListViewRoot.react,comet.profile.timeline.list,via_cold_start,{int(time.time() * 1000)},230210,190055527696468,,",
                "cover_photo_id": str(photo_id),
                "focus": {"x": 0.5, "y": 0.5},
                "target_user_id": self.params['__user'],
                "actor_id": self.params['__user'],
                "client_mutation_id": str(random.randint(1, 10))
            },
            "scale": 1,
            "contextualProfileContext": None
        }
        
        form_data = {
            'av': self.params['__user'], 'doc_id': '31388044007461211',
            'fb_api_caller_class': 'RelayModern',
            'fb_api_req_friendly_name': 'ProfileCometCoverPhotoUpdateMutation',
            'fb_dtsg': self.params['fb_dtsg'], 'jazoest': self.params['jazoest'],
            'lsd': self.params.get('lsd', ''), 'server_timestamps': 'true',
            'variables': json.dumps(variables),
        }

        graphql_headers = self.session.headers.copy()
        graphql_headers.update({
            'Content-Type': 'application/x-www-form-urlencoded',
            'x-fb-lsd': self.params.get('lsd', '')
        })

        try:
            response = self.session.post("https://www.facebook.com/api/graphql/", data=form_data, headers=graphql_headers)
            response.raise_for_status()

            # --- PHẦN SỬA LỖI DUY NHẤT ---
            # Facebook đã đổi tên key thành công từ "cover_photo_update" sang "user_update_cover_photo"
            if "user_update_cover_photo" in response.text:
                print("✅ THÀNH CÔNG! Đã thay đổi ảnh bìa.")
            else:
                print(f"❌ Lỗi khi đặt ảnh bìa. Phản hồi không chứa tín hiệu thành công.")
                print(f"   - Response: {response.text[:400]}")
                
        except Exception as e:
            print(f"❌ Lỗi khi gửi yêu cầu GraphQL: {e}")

    def change_cover_photo(self, image_path):
        print("\n--- BẮT ĐẦU QUY TRÌNH THAY ĐỔI ẢNH BÌA ---")
        photo_id = self._upload_photo_for_cover(image_path)
        if photo_id:
            time.sleep(3) 
            self._set_cover_photo(photo_id)

# --- Ví dụ sử dụng ---
if __name__ == "__main__":
    MY_COOKIE = "c_user=100090235506690; datr=NkeIaKCMoUJsraOmqu1pbJDn; dpr=1.25; fr=14dIAT59qORRU9kkF.AWcc4MEJXpq5Mg3uySVCHkea2OayaCipKBcHbxp3Az28Td591hU.BoiyRR..AAA.0.0.Boj41-.AWdztWOruD23Gn-ltp4D1fACbKU; locale=en_US; presence=C%7B%22t3%22%3A%5B%5D%2C%22utc3%22%3A1754238339161%2C%22v%22%3A1%7D; ps_l=1; ps_n=1; sb=W_J6aF-cqbqjMvg9UF83sbB7; wd=658x730; xs=8%3AVanFN__MjIkmSw%3A2%3A1754238323%3A-1%3A-1;" # Dán cookie của bạn vào đây

    client = FacebookClient(MY_COOKIE)
    
    if client.login_and_get_tokens():
        try:
            root = Tk()
            root.withdraw()
            root.attributes('-topmost', True)
            
            print("\n🖥️  Vui lòng chọn một file ảnh để làm ảnh bìa...")
            image_path = filedialog.askopenfilename(
                title="Chọn ảnh bìa mới",
                filetypes=[("Image files", "*.jpg *.jpeg *.png")]
            )
            
            if image_path:
                client.change_cover_photo(image_path)
            else:
                print("🔴 Đã hủy.")
        except Exception as e:
            print(f"❌ Đã xảy ra lỗi không mong muốn: {e}")
    
    print("\n--- Script đã kết thúc ---")