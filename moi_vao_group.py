import re
import json
import time
import random
from curl_cffi import requests as curl_requests


class FacebookCustomLogin:

    def __init__(self, cookie):
        if not cookie:
            raise ValueError("Cookie không được để trống!")

        self.cookie = cookie
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        self.session = curl_requests.Session(impersonate="chrome110")
        self.session.headers.update(
            {
                "accept-language": "vi-VN,vi;q=0.9",
                "user-agent": self.user_agent,
                "Cookie": self.cookie,
            }
        )
        self.tokens = {}

    def _find_token(self, text, patterns):
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        return None

    def login_and_get_tokens(self, group_id: str) -> dict | None:
        print(" BƯỚC 1: Đăng nhập và lấy các mã bảo mật cần thiết...")
        try:
            print("   - 1/2: Xác thực cookie và lấy token cơ bản...")
            home_response = self.session.get("https://www.facebook.com/me", timeout=30)
            home_response.raise_for_status()
            home_html = home_response.text

            if "login" in str(home_response.url).lower():
                raise Exception("Cookie không hợp lệ hoặc đã hết hạn.")
            print("     -> Cookie hợp lệ.")

            c_user_match = re.search(r"c_user=(\d+)", self.cookie)
            if not c_user_match:
                raise Exception("Không tìm thấy c_user trong cookie.")
            self.tokens["user_id"] = c_user_match.group(1)

            self.tokens["fb_dtsg"] = self._find_token(
                home_html,
                [
                    r'name="fb_dtsg" value="([^"]+)"',
                    r'"DTSGInitialData",\[\],{"token":"([^"]+)"',
                ],
            )
            self.tokens["revision"] = self._find_token(
                home_html, [r'"client_revision":(\d+)', r'"revision":(\d+)']
            )

            print(f"   - 2/2: Truy cập nhóm {group_id} để lấy token ngữ cảnh...")
            group_url = f"https://www.facebook.com/groups/{group_id}"
            group_response = self.session.get(group_url, timeout=30)
            group_response.raise_for_status()
            group_html = group_response.text

            lsd_patterns = [r'"LSD",\[\],{"token":"([^"]+)"']
            jazoest_patterns = [r"jazoest=(\d+)", r'name="jazoest" value="(\d+)"']

            self.tokens["lsd"] = self._find_token(group_html, lsd_patterns)
            self.tokens["jazoest"] = self._find_token(group_html, jazoest_patterns)

            missing_tokens = [
                token
                for token in ["user_id", "fb_dtsg", "lsd", "jazoest", "revision"]
                if not self.tokens.get(token)
            ]
            if missing_tokens:
                raise Exception(
                    f"Không thể lấy đủ mã bảo mật. Thiếu: {', '.join(missing_tokens)}. Có thể cấu trúc trang đã thay đổi."
                )

            print(f" Lấy mã bảo mật thành công! User ID: {self.tokens['user_id']}")
            return self.tokens

        except Exception as e:
            print(f" Lỗi nghiêm trọng khi lấy mã bảo mật: {e}")
            return None


class GroupInviter:
    def __init__(self, cookie, group_id):
        self.group_id = group_id
        self.login_manager = FacebookCustomLogin(cookie)
        self.tokens = self.login_manager.login_and_get_tokens(group_id=self.group_id)
        if not self.tokens:
            raise Exception("Khởi tạo thất bại do không thể đăng nhập và lấy token.")

        self.session = self.login_manager.session
        self.base_url = "https://www.facebook.com/api/graphql/"
        self.session.headers.update(
            {
                "content-type": "application/x-www-form-urlencoded",
                "origin": "https://www.facebook.com",
                "referer": f"https://www.facebook.com/groups/{self.group_id}",
                "sec-fetch-site": "same-origin",
            }
        )

    def _build_common_payload(self):
        return {
            "av": self.tokens["user_id"],
            "__user": self.tokens["user_id"],
            "__a": "1",
            "dpr": "1",
            "__rev": self.tokens["revision"],
            "fb_dtsg": self.tokens["fb_dtsg"],
            "jazoest": self.tokens["jazoest"],
            "lsd": self.tokens["lsd"],
            "fb_api_caller_class": "RelayModern",
            "server_timestamps": "true",
            "locale": "vi_VN",
        }

    def get_invitable_friends(self, max_friends: int = 500) -> list:
        print(
            f"\n  BƯỚC 2: Bắt đầu lấy danh sách bạn bè từ nhóm ID: {self.group_id}..."
        )
        all_friends = []
        cursor = None
        has_next_page = True

        while has_next_page and len(all_friends) < max_friends:
            payload = self._build_common_payload()
            variables = {
                "count": 10,
                "id": self.group_id,
                "scale": 1,
                "after_cursor": cursor,
            }
            payload.update(
                {
                    "fb_api_req_friendly_name": "GroupsCometInviteFriendsCategorizedInviteSearchQuery",
                    "variables": json.dumps(variables),
                    "doc_id": "23947758888181573",
                }
            )

            try:
                print(f"   - Đang tải trang... (đã tìm thấy {len(all_friends)} người)")
                response = self.session.post(self.base_url, data=payload, timeout=30)
                response.raise_for_status()
                data = response.json()

                if "errors" in data and data["errors"]:
                    raise Exception(
                        f"Lỗi từ API Facebook: {data['errors'][0]['message']}"
                    )

                search_results = (
                    data.get("data", {}).get("node", {}).get("invite_member_search", {})
                )
                edges = search_results.get("edges", [])

                for edge in edges:
                    if not edge.get("is_member") and not edge.get("is_invited"):
                        node = edge.get("node", {})
                        if node.get("id") and node.get("name"):
                            all_friends.append({"id": node["id"], "name": node["name"]})

                page_info = search_results.get("page_info", {})
                has_next_page = page_info.get("has_next_page", False)
                cursor = page_info.get("end_cursor")

                time.sleep(random.uniform(1.5, 3.0))

            except Exception as e:
                print(f"   -  Lỗi khi đang lấy danh sách bạn bè: {e}")
                break

        print(f" Hoàn tất lấy danh sách.")
        return all_friends

    def invite_friends_to_group(self, friends_to_invite: list):
        print("\n BƯỚC 3: Bắt đầu gửi lời mời hàng loạt...")
        user_ids_to_invite = [friend["id"] for friend in friends_to_invite]

        batch_size = 10
        for i in range(0, len(user_ids_to_invite), batch_size):
            batch_ids = user_ids_to_invite[i : i + batch_size]
            print(f"   - Đang mời nhóm bạn bè từ {i+1} đến {i+len(batch_ids)}...")

            payload = self._build_common_payload()
            variables = {
                "input": {
                    "attribution_id_v2": f"CometGroupDiscussionRoot.react,comet.group,via_cold_start,{int(time.time() * 1000)},{random.randint(100000, 999999)},2361831622,,",
                    "group_id": self.group_id,
                    "source": "comet_invite_friends",
                    "user_ids": batch_ids,
                    "actor_id": self.tokens["user_id"],
                    "client_mutation_id": str((i // batch_size) + 1),
                },
                "groupID": self.group_id,
            }
            payload.update(
                {
                    "fb_api_req_friendly_name": "useGroupAddMembersMutation",
                    "variables": json.dumps(variables),
                    "doc_id": "31446217038324958",
                }
            )

            try:
                response = self.session.post(self.base_url, data=payload, timeout=30)
                response.raise_for_status()
                print(f"      -> Gửi lời mời thành công cho {len(batch_ids)} người.")
                time.sleep(random.uniform(5.0, 10.0))
            except Exception as e:
                print(f"      ->  Lỗi khi gửi lời mời cho nhóm này: {e}")

        print("\n HOÀN TẤT TOÀN BỘ QUÁ TRÌNH GỬI LỜI MỜI!")


if __name__ == "__main__":
    YOUR_COOKIE = "sb=2HqQaOSUA876eB2Bea5JYKyo; datr=2HqQaBrfUNJRyYuehiJ7aL-8; ps_l=1; ps_n=1; c_user=100027493113100; dpr=1.25; fr=1i0FoNxlMBMG1w2RJ.AWd-m-rL55dUlP2ez-7zKsDnMiXDNmYEahnQ1juMemxX93eS0Vg.Bou-Dv..AAA.0.0.Bou-Dv.AWe2osIDDsxypWTaMNOzvNL3GKs; xs=6%3AaTOOrOm85DRrQQ%3A2%3A1756954376%3A-1%3A-1%3A%3AAcUS-aRXON4YXWecmwF6t9DwOqEJkn37HELE9orTeJY; presence=C%7B%22t3%22%3A%5B%7B%22o%22%3A0%2C%22i%22%3A%22sc.7934225219923071%22%7D%2C%7B%22o%22%3A0%2C%22i%22%3A%22u.249994874874892%22%7D%5D%2C%22utc3%22%3A1757144483161%2C%22v%22%3A1%7D; wd=719x695"
    YOUR_GROUP_ID = "1672912496714682"
    MAX_FRIENDS_TO_INVITE = 200
    print("=== TOOL MỜI BẠN BÈ VÀO NHÓM FACEBOOK ===")

    print(f"Mục tiêu: Mời tối đa {MAX_FRIENDS_TO_INVITE} người.")

    try:
        inviter = GroupInviter(cookie=YOUR_COOKIE, group_id=YOUR_GROUP_ID)

        friends = inviter.get_invitable_friends(max_friends=MAX_FRIENDS_TO_INVITE)

        if friends:
            print(f"\n TÌM THẤY {len(friends)} BẠN BÈ CÓ THỂ MỜI:")
            print("---------------------------------------------")
            for i, friend in enumerate(friends, 1):
                print(f"  {i}. {friend['name']} (ID: {friend['id']})")
            print("---------------------------------------------\n")

            confirm = input(
                f"Bạn có muốn bắt đầu mời {len(friends)} người này vào nhóm không? (nhập 'y' để đồng ý): "
            )
            if confirm.lower() == "y":
                inviter.invite_friends_to_group(friends_to_invite=friends)
            else:
                print("Đã hủy thao tác mời. Chương trình kết thúc.")
        else:
            print(
                "Không tìm thấy bạn bè nào để mời (có thể vì tất cả bạn bè phù hợp đã được mời hoặc đã ở trong nhóm)."
            )

    except Exception as e:
        print(f"\n ĐÃ XẢY RA LỖI KHÔNG MONG MUỐN: {e}")
