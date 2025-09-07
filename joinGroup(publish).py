import json
import time
import re
import os
from urllib.parse import urlencode
from curl_cffi import requests as curl_requests

class FacebookClient:
    def __init__(self, cookie):
        if not cookie:
            raise ValueError("Cookie không được để trống!")
        
        self.cookie = cookie
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36"
        
        self.session = curl_requests.Session(impersonate="chrome110")
        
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

    def login_and_get_tokens(self):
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

            missing_tokens = [token for token in ['fb_dtsg', 'jazoest'] if not self.params.get(token)]
            if missing_tokens:
                raise Exception(f"Không thể lấy đủ mã bảo mật. Thiếu: {', '.join(missing_tokens)}.")

            print(f"✅ Lấy mã bảo mật thành công! User ID: {self.params['__user']}")
            return True
        except Exception as e:
            print(f"❌ Lỗi nghiêm trọng khi lấy mã bảo mật: {e}")
            return False

    def join_group(self, group_id):
        if not self.params.get('__user'):
            print("❌ Cần phải đăng nhập thành công trước (chạy login_and_get_tokens).")
            return

        print(f"\n🔄 BƯỚC 2: Gửi yêu cầu tham gia nhóm ID: {group_id}...")

        # --- PHẦN ĐƯỢC CẬP NHẬT ĐỂ THÊM CÁC TRƯỜNG BỊ THIẾU ---
        variables = {
            "feedType": "DISCUSSION",
            "groupID": str(group_id),
            "input": {
                "action_source": "GROUP_MALL",
                "attribution_id_v2": f"CometGroupDiscussionRoot.react,comet.group,via_cold_start,{int(time.time() * 1000)},885684,2361831622,,",
                "group_id": str(group_id),
                # Bổ sung object tracking bị thiếu
                "group_share_tracking_params": {
                    "app_id": "2220391788200892",
                    "exp_id": "null",
                    "is_from_share": False
                },
                "actor_id": self.params['__user'],
                "client_mutation_id": "1"
            },
            # Bổ sung các trường khác ở cấp cao nhất
            "inviteShortLinkKey": None,
            "isChainingRecommendationUnit": False,
            "renderLocation": "group_mall",
            "scale": 1,
            "source": "GROUP_MALL",
            "__relay_internal__pv__GroupsCometGroupChatLazyLoadLastMessageSnippetrelayprovider": False
        }

        form_data = {
            'av': self.params['__user'],
            '__user': self.params['__user'],
            'fb_dtsg': self.params['fb_dtsg'],
            'jazoest': self.params['jazoest'],
            'lsd': self.params.get('lsd', ''),
            'fb_api_caller_class': 'RelayModern',
            'fb_api_req_friendly_name': 'GroupCometJoinForumMutation',
            'variables': json.dumps(variables),
            'doc_id': '24036324412656910'
        }
        
        graphql_headers = self.session.headers.copy()
        graphql_headers.update({
            'accept': '*/*',
            'content-type': 'application/x-www-form-urlencoded',
            'origin': 'https://www.facebook.com',
            'referer': f'https://www.facebook.com/groups/{group_id}/',
            'x-fb-friendly-name': 'GroupCometJoinForumMutation',
            'x-fb-lsd': self.params.get('lsd', '')
        })

        try:
            url = "https://www.facebook.com/api/graphql/"
            response = self.session.post(url, data=form_data, headers=graphql_headers, timeout=30)
            response.raise_for_status()
            
            response_data = response.json()
            
            if response_data.get('errors'):
                error_message = response_data['errors'][0].get('message', 'Lỗi không xác định từ Facebook.')
                print(f"❌ Lỗi từ API Facebook: {error_message}")
                return

            if response_data.get('data', {}).get('group_request_to_join'):
                print(f"✅ THÀNH CÔNG! Yêu cầu tham gia nhóm {group_id} đã được gửi.")
            else:
                print("⚠️  Hành động không có lỗi nhưng phản hồi không như mong đợi.")
                print(f"   - Phản hồi từ server: {response.text[:500]}")

        except Exception as e:
            print(f"❌ Lỗi khi gửi yêu cầu tham gia nhóm: {e}")
            if 'response' in locals():
                print(f"   - Phản hồi từ server: {response.text[:500]}")


# --- Ví dụ sử dụng ---
if __name__ == "__main__":
    MY_COOKIE = "c_user=100090235506690; datr=NkeIaKCMoUJsraOmqu1pbJDn; dpr=1.25; fr=14dIAT59qORRU9kkF.AWcc4MEJXpq5Mg3uySVCHkea2OayaCipKBcHbxp3Az28Td591hU.BoiyRR..AAA.0.0.Boj41-.AWdztWOruD23Gn-ltp4D1fACbKU; locale=en_US; presence=C%7B%22t3%22%3A%5B%5D%2C%22utc3%22%3A1754238339161%2C%22v%22%3A1%7D; ps_l=1; ps_n=1; sb=W_J6aF-cqbqjMvg9UF83sbB7; wd=658x730; xs=8%3AVanFN__MjIkmSw%3A2%3A1754238323%3A-1%3A-1;"
    TARGET_GROUP_ID = "363657942789633"

    client = FacebookClient(MY_COOKIE)
    
    if client.login_and_get_tokens():
        time.sleep(2)
        client.join_group(TARGET_GROUP_ID)
    else:
        print("\nKhông thể thực hiện hành động do đăng nhập thất bại.")