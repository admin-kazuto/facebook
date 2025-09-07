# --- START OF FILE get_news_feed_robust.py ---

import json
import time
import re
from curl_cffi import requests as curl_requests

# =============================================================================
# LỚP ĐĂNG NHẬP BẰNG COOKIE (Không thay đổi)
# =============================================================================
class FacebookCookieLogin:
    def __init__(self, cookie):
        if not cookie: raise ValueError("Cookie không được để trống!")
        self.cookie, self.user_agent = cookie, "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36"
        self.session = curl_requests.Session(impersonate="chrome110", allow_redirects=True)
        self.session.headers.update({'accept-language': 'vi-VN,vi;q=0.9', 'user-agent': self.user_agent, 'Cookie': self.cookie})
        self.params = {}

    def _find_token(self, text, patterns):
        for p in patterns:
            if (m := re.search(p, text)): return m.group(1)
        return None

    def login_and_get_tokens(self):
        print("🔄 BƯỚC 1: Lấy mã bảo mật...")
        try:
            r = self.session.get("https://www.facebook.com/", timeout=30)
            r.raise_for_status()
            if 'login' in r.url or "checkpoint" in r.url: raise Exception("Cookie không hợp lệ/hết hạn/checkpoint.")
            print("   - Đăng nhập thành công.")
            c_user = re.search(r'c_user=(\d+)', self.cookie).group(1)
            self.params.update({
                '__user': c_user, 'av': c_user,
                'fb_dtsg': self._find_token(r.text, [r'name="fb_dtsg" value="([^"]+)"', r'"DTSGInitialData",\[\],{"token":"([^"]+)"']),
                'jazoest': self._find_token(r.text, [r'name="jazoest" value="(\d+)"', r'jazoest=(\d+)']),
                'lsd': self._find_token(r.text, [r'"LSD",\[\],{"token":"([^"]+)"'])
            })
            if not all(self.params.get(key) for key in ['fb_dtsg', 'jazoest', 'lsd']):
                raise Exception("Không tìm đủ token [fb_dtsg, jazoest, lsd].")
            print(f"✅ Lấy mã bảo mật thành công! User ID: {self.params['__user']}")
            return self.params
        except Exception as e:
            print(f"❌ Lỗi nghiêm trọng khi lấy mã bảo mật: {e}")
            return None

# =============================================================================
# LỚP LẤY BÀI VIẾT (PHIÊN BẢN BẤT TỬ)
# =============================================================================
class FacebookNewsFeedScraper:
    def __init__(self, login_manager: FacebookCookieLogin):
        self.session, self.tokens = login_manager.session, login_manager.params
        self.graphql_url = "https://www.facebook.com/api/graphql/"
        self.session.headers.update({
            'accept': '*/*', 'content-type': 'application/x-www-form-urlencoded',
            'x-fb-friendly-name': 'CometNewsFeedPaginationQuery'
        })

    def parse_and_extract(self, response_json):
        posts, next_cursor = [], None
        try:
            # GIA CỐ BẢO VỆ: Kiểm tra response ở mọi cấp độ
            feed_data = response_json.get('data', {}).get('viewer', {}).get('news_feed', {}).get('edges')

            # Nếu 'edges' không tồn tại (do response rỗng), trả về an toàn
            if feed_data is None:
                print("   - [Cảnh báo] Response từ API không chứa dữ liệu 'edges'. Có thể đã hết feed.")
                return [], None

            for item in feed_data:
                node = item.get('node', {})
                if node.get('__typename') != 'Story': continue
                try:
                    story_section = node['comet_sections']['content']['story']
                    post_data = {
                        'text': story_section.get('message', {}).get('text', ''),
                        'actor': story_section['actors'][0].get('name', 'Không rõ') if story_section.get('actors') else 'Không rõ',
                        'url': story_section.get('wwwURL', node.get('url', 'Không có URL'))
                    }
                    metadata = node['comet_sections']['context_layout']['story']['comet_sections']['metadata']
                    timestamp = metadata[0]['story']['creation_time'] if metadata and metadata[0].get('story') else None
                    post_data['time'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(timestamp)) if timestamp else 'Không có'
                    posts.append(post_data)
                except (KeyError, IndexError, TypeError):
                    continue
            if feed_data: next_cursor = feed_data[-1].get('cursor')
            print(f"   - Phân tích hoàn tất. Tìm thấy {len(posts)} bài viết hợp lệ trong tổng số {len(feed_data)} mục.")
            return posts, next_cursor
        except Exception as e:
            print(f"❌ Lỗi nghiêm trọng khi phân tích JSON: {e}")
            return [], None

    def fetch_feed(self, count=500, cursor=None):
        print(f"\n🔄 Đang tải {count} mục từ News Feed...")
        if cursor: print(f"   - Sử dụng cursor: ...{cursor[-20:]}")
        variables = {"count": count, "cursor": cursor, "feedLocation": "NEWSFEED", "scale": 1}
        data = {
            'av': self.tokens['__user'], '__user': self.tokens['__user'], 'fb_dtsg': self.tokens['fb_dtsg'],
            'jazoest': self.tokens['jazoest'], 'lsd': self.tokens['lsd'], '__a': '1', '__comet_req': '15',
            'fb_api_caller_class': 'RelayModern', 'fb_api_req_friendly_name': 'CometNewsFeedPaginationQuery',
            'variables': json.dumps(variables), 'doc_id': '23883797394650322'
        }
        try:
            r = self.session.post(self.graphql_url, data=data, timeout=30)
            r.raise_for_status()
            for line in r.text.splitlines():
                if line.strip().startswith('{'):
                    return self.parse_and_extract(json.loads(line))
            # Nếu không tìm thấy JSON, trả về một kết quả rỗng an toàn
            return [], None
        except Exception as e:
            print(f"❌ Lỗi khi gọi API GraphQL: {e}")
            if 'r' in locals(): print(f"   - Response: {r.text[:300]}")
            return [], None

# --- VÍ DỤ SỬ DỤNG ---
if __name__ == "__main__":
    MY_COOKIE = "c_user=100090235506690; datr=NkeIaKCMoUJsraOmqu1pbJDn; dpr=1.25; fr=1F20Crau92RA8phwC.AWfQ8Ezbuz0x4GlbfEqv729KrZBIq2GWTfvXBDMMAVQXlpWuTes.BokxFr..AAA.0.0.BokxFr.AWeI1hkXZpMs5ErX2t380kFMYko; locale=en_US; presence=C%7B%22lm3%22%3A%22sc.24265060383106591%22%2C%22t3%22%3A%5B%5D%2C%22utc3%22%3A1754467156999%2C%22v%22%3A1%7D; ps_l=1; ps_n=1; sb=W_J6aF-cqbqjMvg9UF83sbB7; wd=1019x945; xs=8%3AVanFN__MjIkmSw%3A2%3A1754238323%3A-1%3A-1%3A%3AAcU3w_FMV5mw_1FswJ_QF94UQeRiNOI2E0oTolz11A" 
    
    login_manager = FacebookCookieLogin(MY_COOKIE)
    tokens = login_manager.login_and_get_tokens()
    
    if tokens:
        print("\n--- BƯỚC 2: BẮT ĐẦU LẤY BÀI VIẾT ---")
        scraper = FacebookNewsFeedScraper(login_manager)
        all_posts = []
        next_cursor = None
        request_count = 0
        consecutive_empty_responses = 0
        MAX_REQUESTS = 500 # Giới hạn tối đa số lần "lướt xuống"
        
        # Vòng lặp thông minh
        while request_count < MAX_REQUESTS:
            request_count += 1
            print(f"\n--- LẦN TẢI THỨ {request_count} ---")
            
            posts, next_cursor = scraper.fetch_feed(cursor=next_cursor)
            
            if posts:
                all_posts.extend(posts)
                consecutive_empty_responses = 0 # Reset bộ đếm khi có kết quả
            else:
                consecutive_empty_responses += 1 # Tăng bộ đếm nếu không có bài viết

            # Điều kiện dừng
            if not next_cursor:
                print("\n[DỪNG] API không trả về cursor tiếp theo. Đã hết feed.")
                break
            if consecutive_empty_responses >= 5:
                print("\n[DỪNG] Đã có 5 lần tải liên tiếp không tìm thấy bài viết nào. Có thể đã hết hoặc bị kẹt.")
                break
            
            # print("   - Đang chờ 7 giây...")
            time.sleep(2)
        
        if all_posts:
            print(f"\n==============================================")
            print(f"   KẾT QUẢ CUỐI CÙNG: TẢI ĐƯỢC {len(all_posts)} BÀI VIẾT")
            print(f"==============================================")
            for i, post in enumerate(all_posts):
                print(f"\n--- Bài viết {i+1} ---")
                print(f"  Người đăng: {post.get('actor', 'N/A')}")
                print(f"  Thời gian:  {post.get('time', 'N/A')}")
                print(f"  Nội dung:   {post.get('text', 'N/A')[:250].replace(chr(10), ' ')}...")
                print(f"  URL:        {post.get('url', 'N/A')}")
        else:
            print("\n❌ Không lấy được bài viết nào sau tất cả các lần thử.")

    else:
        print("\n❌ Đăng nhập thất bại.")
    