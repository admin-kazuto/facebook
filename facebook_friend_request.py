import re
import json
import random
from curl_cffi import requests as curl_requests


class FacebookFriendAdder:
    def __init__(self, cookie):
        if not cookie:
            raise ValueError("Cookie không được để trống!")

        self.cookie = cookie
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36"
        self.session = curl_requests.Session(impersonate="chrome110")
        self.tokens = {}

    def login(self) -> bool:
        print(" BƯỚC 1: Đăng nhập bằng cookie và lấy mã bảo mật...")
        try:
            self.session.headers.update(
                {
                    "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
                    "accept-language": "vi-VN,vi;q=0.9",
                    "upgrade-insecure-requests": "1",
                    "sec-fetch-dest": "document",
                    "sec-fetch-mode": "navigate",
                    "sec-fetch-site": "same-origin",
                    "user-agent": self.user_agent,
                    "Cookie": self.cookie,
                }
            )
            response = self.session.get("https://www.facebook.com/me", timeout=30)
            response.raise_for_status()
            html_content = response.text
            if "login" in str(response.url).lower():
                raise Exception("Cookie không hợp lệ hoặc đã hết hạn.")
            print("   -  Đăng nhập bằng cookie thành công.")

            c_user_match = re.search(r"c_user=(\d+)", self.cookie)
            if not c_user_match:
                raise Exception("Không tìm thấy c_user trong cookie.")
            self.tokens["user_id"] = c_user_match.group(1)

            self.tokens["fb_dtsg"] = self._find_token(
                html_content,
                [
                    r'"DTSGInitialData",\[\],{"token":"([^"]+)"',
                    r'name="fb_dtsg" value="([^"]+)"',
                ],
            )
            self.tokens["jazoest"] = self._find_token(
                html_content, [r"jazoest=(\d+)", r'name="jazoest" value="([^"]+)"']
            )
            self.tokens["lsd"] = self._find_token(
                html_content,
                [r'\["LSD",\[\],{"token":"([^"]+)"}', r'name="lsd" value="([^"]+)"'],
            )
            self.tokens["revision"] = self._find_token(
                html_content, [r'"revision":(\d+)', r'"client_revision":(\d+)']
            )

            missing = [
                t
                for t in ["user_id", "fb_dtsg", "jazoest", "lsd", "revision"]
                if not self.tokens.get(t)
            ]
            if missing:
                raise Exception(
                    f"Không thể lấy đủ mã bảo mật. Thiếu: {', '.join(missing)}."
                )

            print(
                f"   -  Lấy mã bảo mật thành công! User ID: {self.tokens['user_id']}"
            )
            return True
        except Exception as e:
            print(f"   -  Lỗi nghiêm trọng khi đăng nhập/lấy token: {e}")
            return False

    def _find_token(self, text, patterns):
        for pattern in patterns:
            match = re.search(pattern, text, re.DOTALL)
            if match:
                return match.group(1)
        return None

    def check_friendship_status(self, target_user_id: str) -> str | None:
        print(
            f"\n🔄 BƯỚC 2: Kiểm tra trạng thái mối quan hệ với ID: {target_user_id}..."
        )
        try:
            profile_url = f"https://www.facebook.com/profile.php?id={target_user_id}"
            response = self.session.get(profile_url, timeout=30)
            response.raise_for_status()
            html_content = response.text

            # <<< PATTERN CUỐI CÙNG, CHÍNH XÁC NHẤT >>>
            # Tìm chính xác khối "restrictable_profile_owner" chứa cả ID và trạng thái
            pattern = (
                r'"restrictable_profile_owner":{[^}]+"id":"'
                + re.escape(target_user_id)
                + r'".*?"friendship_status":"([A-Z_]+)"'
            )
            status_match = re.search(pattern, html_content)

            if not status_match:
                with open("debug_page.html", "w", encoding="utf-8") as f:
                    f.write(html_content)
                raise Exception(
                    "Không tìm thấy cấu trúc 'restrictable_profile_owner' chứa friendship_status. Vui lòng kiểm tra file 'debug_page.html'."
                )

            status = status_match.group(1)
            print(f"   -  Trạng thái hiện tại: {status}")
            return status
        except Exception as e:
            print(f"   -  Không thể kiểm tra trạng thái: {e}")
            return None

    def _perform_send_request(self, target_user_id: str):
        print(f"\n🔄 BƯỚC 3: Gửi lời mời kết bạn đến ID: {target_user_id}...")
        try:
            url = "https://www.facebook.com/api/graphql/"
            variables = {
                "input": {
                    "friend_requestee_ids": [str(target_user_id)],
                    "friending_channel": "PROFILE_BUTTON",
                    "actor_id": self.tokens["user_id"],
                    "client_mutation_id": str(random.randint(1, 10)),
                },
                "scale": 1,
            }
            payload = {
                "av": self.tokens["user_id"],
                "__user": self.tokens["user_id"],
                "fb_dtsg": self.tokens["fb_dtsg"],
                "jazoest": self.tokens["jazoest"],
                "lsd": self.tokens["lsd"],
                "__rev": self.tokens["revision"],
                "fb_api_caller_class": "RelayModern",
                "fb_api_req_friendly_name": "FriendingCometFriendRequestSendMutation",
                "variables": json.dumps(variables),
                "doc_id": "24682827627988124",
                "server_timestamps": "true",
            }
            self.session.headers.update(
                {
                    "Referer": f"https://www.facebook.com/profile.php?id={target_user_id}",
                    "x-fb-friendly-name": payload["fb_api_req_friendly_name"],
                    "accept": "*/*",
                    "sec-fetch-dest": "empty",
                    "sec-fetch-mode": "cors",
                }
            )
            response = self.session.post(url, data=payload, timeout=30)
            data = json.loads(response.text.splitlines()[0])
            if data.get("data", {}).get("friend_request_send"):
                print(f"   -  Gửi lời mời thành công!")
            else:
                print(f"   -  Gửi lời mời thất bại. Phản hồi: {data}")
        except Exception as e:
            print(f"   -  Lỗi khi gửi request: {e}")

    def run(self, target_user_id: str):
        status = self.check_friendship_status(target_user_id)
        if status == "CAN_REQUEST":
            self._perform_send_request(target_user_id)
        elif status == "ARE_FRIENDS":
            print("\n  HÀNH ĐỘNG BỊ DỪNG: Bạn và người này đã là bạn bè.")
        elif status == "OUTGOING_REQUEST":
            print("\n  HÀNH ĐỘNG BỊ DỪNG: Bạn đã gửi lời mời cho người này rồi.")
        elif status == "INCOMING_REQUEST":
            print("\n  HÀNH ĐỘNG BỊ DỪNG: Người này đã gửi lời mời cho bạn.")
        else:
            print(
                "\n HÀNH ĐỘNG BỊ DỪNG: Không thể xác định trạng thái hoặc đã có lỗi xảy ra."
            )

    def close_session(self):
        self.session.close()
        print("\n Session đã được đóng.")


if __name__ == "__main__":
    my_cookie = "" #cookie
    target_id_to_add = "" #id muốn kết bạn

    if "c_user=..." in my_cookie or "ID_CUA_NGUOI_BAN" in target_id_to_add:
        print("LỖI: Vui lòng thay thế cookie và target_id_to_add trong code.")
    else:
        adder = FacebookFriendAdder(cookie=my_cookie)
        try:
            if adder.login():
                adder.run(target_user_id=target_id_to_add)
        finally:
            adder.close_session()
