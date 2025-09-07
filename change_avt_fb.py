import json
import time
import re
import os
import random
import uuid # Dùng để tạo boundary ngẫu nhiên
from tkinter import Tk, filedialog
from urllib.parse import urlencode
from curl_cffi import requests as curl_requests

class FacebookAvatarChanger:
    def __init__(self, cookie):
        if not cookie:
            raise ValueError("Cookie không được để trống!")
        
        self.cookie = cookie
        # Cập nhật user-agent để khớp với header bạn cung cấp
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36"
        self.session = curl_requests.Session(impersonate="chrome110") # Giữ impersonate để tương thích curl_cffi
        self.session.headers.update({
            'accept-language': 'vi-VN,vi;q=0.9',
            'user-agent': self.user_agent,
            'Cookie': self.cookie
        })
        self.params = {}

    def _find_token(self, text, patterns):
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        return None

    def _get_tokens(self):
        print("🔄 BƯỚC 1: Lấy mã bảo mật...")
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
            
            # Cập nhật pattern để lấy token chính xác hơn từ giao diện mới
            dtsg_patterns = [r'name="fb_dtsg" value="([^"]+)"', r'"DTSGInitialData",\[\],{"token":"([^"]+)"', r'"token":"([^"]+)"']
            jazoest_patterns = [r'name="jazoest" value="(\d+)"', r'"jazoest" value="(\d+)"', r'jazoest=(\d+)']
            lsd_patterns = [r'"LSD",\[\],{"token":"([^"]+)"']

            self.params['fb_dtsg'] = self._find_token(html_content, dtsg_patterns)
            self.params['jazoest'] = self._find_token(html_content, jazoest_patterns)
            self.params['lsd'] = self._find_token(html_content, lsd_patterns)

            missing_tokens = [token for token in ['fb_dtsg', 'jazoest'] if not self.params.get(token)]
            if missing_tokens:
                 # LSD đôi khi không cần thiết, chỉ cần fb_dtsg và jazoest
                raise Exception(f"Không thể lấy đủ mã bảo mật. Thiếu: {', '.join(missing_tokens)}.")

            print(f"✅ Lấy mã bảo mật thành công! User ID: {self.params['__user']}")
            return True
        except Exception as e:
            print(f"❌ Lỗi nghiêm trọng khi lấy mã bảo mật: {e}")
            return False

    def _upload_photo(self, image_path):
        print("\n🔄 BƯỚC 2: Tải ảnh lên máy chủ...")
        url_params = {
            'profile_id': self.params['__user'], 'photo_source': 57,
            'av': self.params['av'], '__user': self.params['__user'], '__a': 1,
        }
        upload_url = f"https://www.facebook.com/profile/picture/upload/?{urlencode(url_params)}"
        form_data_text = {
            'fb_dtsg': self.params['fb_dtsg'], 'jazoest': self.params['jazoest'],
        }
        if self.params.get('lsd'): # Chỉ thêm lsd nếu có
            form_data_text['lsd'] = self.params['lsd']

        boundary = '----WebKitFormBoundary' + str(uuid.uuid4()).replace('-', '')
        body = []
        for name, value in form_data_text.items():
            body.append(f'--{boundary}'.encode('utf-8'))
            body.append(f'Content-Disposition: form-data; name="{name}"'.encode('utf-8'))
            body.append(b'')
            body.append(str(value).encode('utf-8'))

        response = None
        try:
            with open(image_path, 'rb') as image_file:
                file_content = image_file.read()
                filename = os.path.basename(image_path)
                body.append(f'--{boundary}'.encode('utf-8'))
                body.append(f'Content-Disposition: form-data; name="photo"; filename="{filename}"'.encode('utf-8'))
                body.append(b'Content-Type: image/jpeg')
                body.append(b'')
                body.append(file_content)
            body.append(f'--{boundary}--'.encode('utf-8'))
            final_body = b'\r\n'.join(body)

            upload_headers = self.session.headers.copy()
            upload_headers.update({
                'accept': '*/*',
                'origin': 'https://www.facebook.com',
                'referer': f'https://www.facebook.com/profile.php?id={self.params["__user"]}',
                'Content-Type': f'multipart/form-data; boundary={boundary}',
            })
            
            print(f"   - Đang gửi file '{filename}'...")
            response = self.session.post(upload_url, data=final_body, headers=upload_headers, timeout=60)
            response.raise_for_status()

            data = json.loads(response.text.lstrip('for (;;);'))
            if data.get("error"):
                raise Exception(f"Facebook trả về lỗi: {data.get('errorSummary', 'Không có chi tiết')}")
            
            photo_id = data.get('payload', {}).get('fbid')
            if not photo_id:
                raise ValueError("Không tìm thấy ID ảnh (fbid) trong phản hồi sau khi upload.")
            
            print(f"✅ Tải ảnh lên thành công! ID ảnh (fbid): {photo_id}")
            return photo_id
        except Exception as e:
            print(f"❌ Lỗi trong quá trình upload: {e}")
            if response is not None:
                print(f"   - Phản hồi từ server: {response.text[:300]}...")
            return None

    def _set_profile_picture(self, photo_id):
        print("\n🔄 BƯỚC 3: Gửi yêu cầu đặt ảnh đại diện...")
        
        graphql_url = "https://www.facebook.com/api/graphql/"
        
        # --- Chuẩn bị 'variables' cho yêu cầu GraphQL ---
        variables = {
            "input": {
                "attribution_id_v2": f"ProfileCometTimelineListViewRoot.react,comet.profile.timeline.list,via_cold_start,{int(time.time() * 1000)},822056,190055527696468,,",
                "caption": "",
                "existing_photo_id": photo_id, # Sử dụng photo_id từ bước 2
                "expiration_time": None,
                "profile_id": self.params['__user'],
                "profile_pic_method": "EXISTING",
                "profile_pic_source": "TIMELINE",
                "scaled_crop_rect": {"height": 1, "width": 1, "x": 0, "y": 0},
                "skip_cropping": True,
                "actor_id": self.params['__user'],
                "client_mutation_id": "1"
            },
            "isPage": False,
            "isProfile": True,
            "sectionToken": "UNKNOWN",
            "collectionToken": "UNKNOWN",
            "scale": 1, # Có thể dùng 1, 1.5, 2 tùy dpr
            "__relay_internal__pv__ProfileGeminiIsCoinFlipEnabledrelayprovider": False
        }

        # --- Chuẩn bị toàn bộ form data ---
        form_data = {
            'av': self.params['__user'],
            '__user': self.params['__user'],
            '__a': '1',
            '__req': '19', # Có thể là một số ngẫu nhiên hoặc tăng dần
            '__hs': '20298.HYP:comet_pkg.2.1...0', # Giá trị này có thể giữ nguyên
            'dpr': '1',
            '__ccg': 'GOOD',
            'fb_dtsg': self.params['fb_dtsg'],
            'jazoest': self.params['jazoest'],
            'lsd': self.params.get('lsd', ''), # Lấy lsd nếu có
            '__spin_r': '1025231481', # Các giá trị spin có thể không quá quan trọng
            '__spin_b': 'trunk',
            '__spin_t': str(int(time.time())),
            'fb_api_caller_class': 'RelayModern',
            'fb_api_req_friendly_name': 'ProfileCometProfilePictureSetMutation',
            'variables': json.dumps(variables), # Quan trọng: biến 'variables' phải là một chuỗi JSON
            'server_timestamps': 'true',
            'doc_id': '30671985465781286' # Đây là ID của hành động
        }

        # --- Chuẩn bị header cho yêu cầu GraphQL ---
        set_avatar_headers = self.session.headers.copy()
        set_avatar_headers.update({
            'accept': '*/*',
            'content-type': 'application/x-www-form-urlencoded',
            'origin': 'https://www.facebook.com',
            'referer': f'https://www.facebook.com/profile.php?id={self.params["__user"]}',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-origin',
            'x-fb-friendly-name': 'ProfileCometProfilePictureSetMutation',
            'x-fb-lsd': self.params.get('lsd', '')
        })

        try:
            print("   - Đang xác nhận thay đổi ảnh đại diện...")
            response = self.session.post(graphql_url, data=form_data, headers=set_avatar_headers, timeout=30)
            response.raise_for_status()

            # Phản hồi thành công thường chứa "profile_picture_set"
            response_text = response.text
            if "profile_picture_set" in response_text.lower():
                print("✅ THÀNH CÔNG! Đã thay đổi ảnh đại diện.")
                return True
            else:
                # In ra phản hồi để gỡ lỗi nếu không thành công
                print("   - Phản hồi từ server không như mong đợi.")
                print(f"   - Response: {response_text[:400]}...")
                return False

        except Exception as e:
            print(f"❌ Lỗi khi đặt ảnh đại diện: {e}")
            if 'response' in locals():
                print(f"   - Phản hồi từ server: {response.text[:300]}...")
            return False

    def change_avatar(self, image_path):
        """
        Luồng hoàn chỉnh để thay đổi ảnh đại diện:
        1. Lấy token
        2. Tải ảnh lên và nhận photo_id
        3. Dùng photo_id để đặt làm ảnh đại diện
        """
        print("--- BẮT ĐẦU QUY TRÌNH THAY ĐỔI AVATAR ---")
        if not self._get_tokens():
            return
        
        photo_id = self._upload_photo(image_path)
        
        if photo_id:
            time.sleep(3) 
            self._set_profile_picture(photo_id)

def main():
    my_cookie = "c_user=100090235506690; datr=NkeIaKCMoUJsraOmqu1pbJDn; dpr=1.25; fr=14dIAT59qORRU9kkF.AWcc4MEJXpq5Mg3uySVCHkea2OayaCipKBcHbxp3Az28Td591hU.BoiyRR..AAA.0.0.Boj41-.AWdztWOruD23Gn-ltp4D1fACbKU; locale=en_US; presence=C%7B%22t3%22%3A%5B%5D%2C%22utc3%22%3A1754238339161%2C%22v%22%3A1%7D; ps_l=1; ps_n=1; sb=W_J6aF-cqbqjMvg9UF83sbB7; wd=658x730; xs=8%3AVanFN__MjIkmSw%3A2%3A1754238323%3A-1%3A-1;"
    try:
        root = Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        
        print("\n🖥️  Vui lòng chọn một file ảnh để làm avatar...")
        image_path = filedialog.askopenfilename(
            title="Chọn ảnh đại diện mới",
            filetypes=[("Image files", "*.jpg *.jpeg *.png")]
        )
        
        if not image_path:
            print("🔴 Đã hủy.")
            return
        
        print(f"✔️  Bạn đã chọn file: {os.path.basename(image_path)}")
        
        changer = FacebookAvatarChanger(my_cookie)
        changer.change_avatar(image_path)

    except Exception as e:
        print(f"\n❌ Đã xảy ra lỗi không mong muốn: {e}")
    finally:
        print("\n--- Script đã kết thúc ---")

if __name__ == "__main__":
    main()