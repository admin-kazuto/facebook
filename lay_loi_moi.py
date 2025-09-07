# --- File: lay_loi_moi_v4.py ---

import re
import json
from curl_cffi import requests as curl_requests
import html


class FacebookRequestFetcher:
    def __init__(self, cookie):
        if not cookie:
            raise ValueError("Cookie không được để trống!")

        self.cookie = cookie
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36"
        self.session = curl_requests.Session(impersonate="chrome110")
        self.session.headers.update(
            {
                "accept-language": "vi-VN,vi;q=0.9",
                "user-agent": self.user_agent,
                "Cookie": self.cookie,
            }
        )
        self.tokens = {}

    def login_and_get_tokens(self) -> bool:
        print(" BƯỚC 1: Đăng nhập và lấy mã bảo mật...")
        try:
            response = self.session.get(
                "https://www.facebook.com/friends/requests", timeout=30
            )
            response.raise_for_status()
            html_content = response.text
            if "login" in str(response.url).lower():
                raise Exception("Cookie không hợp lệ hoặc đã hết hạn.")

            self.tokens["fb_dtsg"] = re.search(
                r'"DTSGInitialData",\[\],{"token":"([^"]+)"', html_content
            ).group(1)
            self.tokens["jazoest"] = re.search(r"jazoest=(\d+)", html_content).group(1)
            self.tokens["lsd"] = re.search(
                r'\["LSD",\[\],{"token":"([^"]+)"}', html_content
            ).group(1)

            print("   -  Lấy mã bảo mật thành công.")
            return True
        except Exception as e:
            print(f"   -  Lỗi khi lấy mã bảo mật: {e}")
            return False

    def get_all_friend_requests(self):
        print("\ BƯỚC 2: Gửi request GraphQL để lấy toàn bộ danh sách lời mời...")
        try:
            DOC_ID_DANH_SACH = "24062887186648527"
            VARIABLES_DANH_SACH = {"count": 500, "scale": 1}

            url = "https://www.facebook.com/api/graphql/"
            payload = {
                "av": re.search(r"c_user=(\d+)", self.cookie).group(1),
                "fb_dtsg": self.tokens["fb_dtsg"],
                "jazoest": self.tokens["jazoest"],
                "lsd": self.tokens["lsd"],
                "variables": json.dumps(VARIABLES_DANH_SACH),
                "doc_id": DOC_ID_DANH_SACH,
                "fb_api_caller_class": "RelayModern",
                "fb_api_req_friendly_name": "FriendingCometFriendRequestsSectionPanelPaginationQuery",
            }

            self.session.headers.update(
                {
                    "accept": "*/*",
                    "origin": "https://www.facebook.com",
                    "referer": "https://www.facebook.com/friends/requests",
                    "content-type": "application/x-www-form-urlencoded",
                    "sec-fetch-dest": "empty",
                    "sec-fetch-mode": "cors",
                }
            )

            response = self.session.post(url, data=payload, timeout=30)
            response.raise_for_status()
            data = json.loads(response.text.splitlines()[0])

            requests_list = (
                data.get("data", {})
                .get("viewer", {})
                .get("friending_possibilities", {})
                .get("edges", [])
            )

            if not requests_list:
                print(
                    "\
                     Không có lời mời kết bạn nào đang chờ."
                )
                return

            print(
                f"\
                 Tìm thấy {len(requests_list)} lời mời kết bạn đang chờ:"
            )

            for item in requests_list:
                node = item.get("node", {})
                uid = node.get("id")

                # <<< THAY ĐỔI QUAN TRỌNG NHẤT Ở ĐÂY >>>
                # Lấy tên trực tiếp, vì json.loads đã xử lý Unicode
                name = node.get("name", "")

                # Vẫn giữ html.unescape để xử lý các ký tự đặc biệt như &amp; nếu có
                name = html.unescape(name)

                if uid and name:
                    print(f"  - UID: {uid:<18} | Tên: {name}")

        except Exception as e:
            print(f"   -  Lỗi khi lấy danh sách: {e}")
            if "data" in locals():
                print(f"   - Dữ liệu nhận được (có thể có lỗi): {data}")

    def close_session(self):
        self.session.close()
        print("\ Session đã được đóng.")


if __name__ == "__main__":
    my_cookie = "datr=K2eyaKz1hVkBDIXCEIpob7AM; sb=K2eyaAVRvRnO2ORPXYEQ3Nid; c_user=100069645502749; ps_l=1; ps_n=1; wd=1920x945; presence=C%7B%22t3%22%3A%5B%7B%22o%22%3A0%2C%22i%22%3A%22u.61573969912357%22%7D%2C%7B%22o%22%3A0%2C%22i%22%3A%22sc.7902227066530894%22%7D%5D%2C%22utc3%22%3A1756537052147%2C%22v%22%3A1%7D; fr=1tXmhhmsGRu94Hhgv.AWdrB4Yf8DPrSTEp3kGeYXlzES0Vbre_VyNn9oErHTBOXyqw1NQ.Bosqs0..AAA.0.0.Bosqs0.AWeLCLZeN3ASLJaWXRLWaMG-rYI; xs=44%3AvHzKo7ojxNtBSQ%3A2%3A1756522300%3A-1%3A-1%3A%3AAcW2xdXhclTVR44KaK7WJgzJbOFgjRJnmMkAJemXIQ"
    if "c_user=...;" in my_cookie:
        print("LỖI: Vui lòng thay thế cookie của bạn vào biến 'my_cookie'.")
    else:
        fetcher = FacebookRequestFetcher(cookie=my_cookie)
        try:
            if fetcher.login_and_get_tokens():
                fetcher.get_all_friend_requests()
        finally:
            fetcher.close_session()
