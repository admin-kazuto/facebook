# --- File: huy_ket_ban_v8.py ---

import re
import json
import random
from curl_cffi import requests as curl_requests


class FacebookFriendCanceler:
    # ... (toàn bộ code __init__, login, _find_token giữ nguyên như bản v6) ...
    def __init__(self, cookie):
        if not cookie:
            raise ValueError("Cookie không được để trống!")

        self.cookie = cookie
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36"
        self.session = curl_requests.Session(impersonate="chrome110")
        self.tokens = {}

    def login(self) -> bool:
        print("🔄 BƯỚC 1: Đăng nhập bằng cookie và lấy mã bảo mật...")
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
            print("   - ✅ Đăng nhập bằng cookie thành công.")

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
                f"   - ✅ Lấy mã bảo mật thành công! User ID: {self.tokens['user_id']}"
            )
            return True
        except Exception as e:
            print(f"   - ❌ Lỗi nghiêm trọng khi đăng nhập/lấy token: {e}")
            return False

    def _find_token(self, text, patterns):
        for pattern in patterns:
            match = re.search(pattern, text, re.DOTALL)
            if match:
                return match.group(1)
        return None

    # <<< HÀM NÂNG CẤP >>>
    def check_friendship_status(self, target_user_id: str) -> str | None:
        print(
            f"\n🔄 BƯỚC 2: Kiểm tra trạng thái mối quan hệ với ID: {target_user_id}..."
        )
        try:
            profile_url = f"https://www.facebook.com/profile.php?id={target_user_id}"
            response = self.session.get(profile_url, timeout=30)
            response.raise_for_status()
            html_content = response.text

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
            print(f"   - ✅ Trạng thái hiện tại: {status}")
            return status
        except Exception as e:
            print(f"   - ❌ Không thể kiểm tra trạng thái: {e}")
            return None

    def _perform_cancel_request(self, target_user_id: str):
        print(f"\n🔄 BƯỚC 3: Hủy lời mời kết bạn đến ID: {target_user_id}...")
        try:
            url = "https://www.facebook.com/api/graphql/"
            variables = {
                "input": {
                    "cancelled_friend_requestee_id": str(target_user_id),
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
                "fb_api_req_friendly_name": "FriendingCometFriendRequestCancelMutation",
                "variables": json.dumps(variables),
                "doc_id": "7885384641585723",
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
            new_status = (
                data.get("data", {})
                .get("friend_request_cancel", {})
                .get("cancelled_friend_requestee", {})
                .get("friendship_status")
            )
            if new_status == "CAN_REQUEST":
                print(f"   - ✅ Hủy lời mời thành công!")
            else:
                print(f"   - ❌ Hủy lời mời thất bại. Phản hồi: {data}")
        except Exception as e:
            print(f"   - ❌ Lỗi khi gửi request: {e}")

    def run(self, target_user_id: str):
        status = self.check_friendship_status(target_user_id)
        if status == "OUTGOING_REQUEST":
            self._perform_cancel_request(target_user_id)
        elif status == "CAN_REQUEST":
            print("\n⏹️  HÀNH ĐỘNG BỊ DỪNG: Không có lời mời nào để hủy.")
        elif status == "ARE_FRIENDS":
            print("\n⏹️  HÀNH ĐỘNG BỊ DỪNG: Bạn và người này đã là bạn bè.")
        else:
            print(
                "\n⏹️  HÀNH ĐỘNG BỊ DỪNG: Không thể thực hiện hành động này với trạng thái hiện tại hoặc đã có lỗi xảy ra."
            )

    def close_session(self):
        self.session.close()
        print("\nℹ️ Session đã được đóng.")


if __name__ == "__main__":
    my_cookie = "datr=K2eyaKz1hVkBDIXCEIpob7AM; sb=K2eyaAVRvRnO2ORPXYEQ3Nid; c_user=100069645502749; xs=44%3AvHzKo7ojxNtBSQ%3A2%3A1756522300%3A-1%3A-1; fr=0zSBuSg3y1SoC6oEq.AWd1DOvqW6Wm0FRgWadd3Mt_0dt1y2gm_maB1joXRbda9xy6w0U.Bosmcr..AAA.0.0.Bosmc_.AWfMgky4sPZ7aititMtOJg1tdec; wd=1365x945; presence=C%7B%22t3%22%3A%5B%5D%2C%22utc3%22%3A1756523145903%2C%22v%22%3A1%7D"
    target_id_to_cancel = "100090235506690"

    if "c_user=..." in my_cookie or "ID_CUA_NGUOI_BAN" in target_id_to_cancel:
        print("LỖI: Vui lòng thay thế cookie và target_id_to_cancel trong code.")
    else:
        canceler = FacebookFriendCanceler(cookie=my_cookie)
        try:
            if canceler.login():
                canceler.run(target_user_id=target_id_to_cancel)
        finally:
            canceler.close_session()
