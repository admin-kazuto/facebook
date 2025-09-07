import json
import time
import re
import random
from curl_cffi import requests

class FacebookGroupScanner:
    def __init__(self, cookie: str, group_id: str):
        if not cookie:
            raise ValueError("Cookie không được để trống!")
        
        self.cookie = cookie
        self.session = requests.Session(impersonate="chrome110")
        
        self.user_id = None
        self.jazoest = None
        self.lsd_token = None
        self.dtsg_token = None
        
        self.base_headers = {
            'accept': '*/*', 'accept-language': 'vi,en;q=0.9',
            'content-type': 'application/x-www-form-urlencoded', 'origin': 'https://www.facebook.com',
            'priority': 'u=1, i', 'referer': f'https://www.facebook.com/groups/{group_id}/',
            'sec-ch-ua': '"Not)A;Brand";v="8", "Chromium";v="138", "Google Chrome";v="138"',
            'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"', 'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors', 'sec-fetch-site': 'same-origin',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
            'Cookie': self.cookie
        }
        self.session.headers.update(self.base_headers)
        
        print("🔄 BƯỚC 1: Xác thực và lấy Tokens...")
        if not self._get_tokens():
            raise Exception("Khởi tạo thất bại: Không thể lấy token.")

    def _find_token(self, text, patterns):
        for pattern in patterns:
            match = re.search(pattern, text)
            if match: return match.group(1)
        return None
    
    def _get_tokens(self):
        print("   - Đang thử đăng nhập và lấy Tokens...")
        try:
            res = self.session.get("https://www.facebook.com/me", timeout=20, allow_redirects=True)
            res.raise_for_status()
            html_content = res.text
            if 'login' in str(res.url).lower(): raise Exception("Cookie không hợp lệ hoặc đã hết hạn.")
            print("   - Đăng nhập bằng cookie thành công.")
            
            c_user_match = re.search(r'c_user=(\d+)', self.cookie)
            if not c_user_match : raise Exception("Không tìm thấy c_user trong cookie.")
            self.user_id = c_user_match.group(1)
            
            dtsg_patterns = [r'name="fb_dtsg" value="([^"]+)"', r'"DTSGInitialData",\[\],{"token":"([^"]+)"']
            jazoest_patterns = [r'name="jazoest" value="(\d+)"', r'jazoest=(\d+)']
            lsd_patterns = [r'"LSD",\[\],{"token":"([^"]+)"']
            
            self.dtsg_token = self._find_token(html_content, dtsg_patterns)
            self.jazoest = self._find_token(html_content, jazoest_patterns)
            self.lsd_token = self._find_token(html_content, lsd_patterns)
            
            if not all([self.dtsg_token, self.jazoest]):
                raise Exception("Không thể lấy đủ mã bảo mật (DTSG, Jazoest).")
            
            print(f"✅ Lấy Token thành công! User ID: {self.user_id}")
            return True
        except Exception as e:
            print(f"❌ Lỗi: {e}")
            return False

    def scan_posts(self, group_id: str, max_posts: int = 100):
        print(f"\n🔄 BƯỚC 2: Bắt đầu quét các bài viết trong nhóm {group_id}...")
        
        api_url = 'https://www.facebook.com/api/graphql/'
        post_count = 0
        has_next_page = True
        current_cursor = None
        all_posts_data = []
        
        # doc_id và friendly_name cho chức năng quét bài viết
        doc_id = '30588537964094217'
        friendly_name = 'GroupsCometFeedRegularStoriesPaginationQuery'

        while has_next_page and post_count < max_posts:
            # <<< SỬA LỖI QUAN TRỌNG: Tối giản hóa variables theo mẫu thành công >>>
            variables = {
                "count": 10,
                "cursor": current_cursor,
                "id": group_id,
                "scale": 1,
                "sortingSetting": "CHRONOLOGICAL" # Lấy bài mới nhất để phân trang ổn định
            }

            # <<< Tối giản hóa payload theo mẫu thành công >>>
            payload = {
                'av': self.user_id,
                '__user': self.user_id,
                'fb_dtsg': self.dtsg_token,
                'jazoest': self.jazoest,
                'lsd': self.lsd_token,
                'fb_api_caller_class': 'RelayModern',
                'fb_api_req_friendly_name': friendly_name,
                'variables': json.dumps(variables),
                'doc_id': doc_id
            }
            
            print(f"--- Đang tải trang (đã quét {post_count}/{max_posts} bài)...")
            try:
                response = self.session.post(api_url, data=payload, headers=self.base_headers)
                response.raise_for_status()
                
                # Facebook trả về nhiều dòng, nhưng dữ liệu chính thường ở dòng đầu
                first_line = response.text.strip().split('\n')[0]
                data = json.loads(first_line)

                group_feed = data.get('data', {}).get('node', {}).get('group_feed')
                if not group_feed:
                    print("   - Không tìm thấy 'group_feed' trong phản hồi. Dừng lại.")
                    break

                edges = group_feed.get('edges', [])
                if not edges and current_cursor is None:
                    print("   - Không có bài viết trong phản hồi đầu tiên. Thử lấy cursor từ header...")
                    # Logic để thử lấy cursor từ header nếu có, dù ít khả năng
                    try:
                        header_edge = json.loads(response.text.strip().split('\n')[1])
                        cursor_from_header = header_edge.get('data',{}).get('cursor')
                        if cursor_from_header:
                            current_cursor = cursor_from_header
                            print(f"   - Đã lấy được cursor từ header: {current_cursor[:30]}...")
                            continue # Bỏ qua vòng lặp này và thử lại với cursor mới
                    except:
                        pass # Bỏ qua nếu không parse được dòng thứ 2
                
                for edge in edges:
                    story = edge.get('node', {})
                    if story and story.get('__typename') == 'Story':
                        if post_count >= max_posts: break
                        post_count += 1
                        
                        feedback_context = story.get('feedback', {}).get('story_ufi_container', {}).get('story', {}).get('feedback_context', {}).get('feedback_target_with_context', {})
                        comet_renderer = feedback_context.get('comet_ufi_summary_and_actions_renderer', {})
                        feedback_data = comet_renderer.get('feedback', {})
                        post_id = story.get('post_id', 'Không có ID')
                        message = story.get('comet_sections', {}).get('content', {}).get('story', {}).get('message', {}).get('text', 'Không có nội dung')
                        reaction_count = feedback_data.get('reaction_count', {}).get('count', 0)
                        comment_data = comet_renderer.get('comments_count_summary_renderer', {}).get('feedback', {}).get('comment_rendering_instance', {}).get('comments', {})
                        comment_count = comment_data.get('total_count', 0)
                        share_count = feedback_data.get('share_count', {}).get('count', 0)

                        post_info = {"uid_bai_viet": post_id, "so_luong_reaction": reaction_count, "so_luong_comment": comment_count, "so_luong_share": share_count, "noi_dung": message}
                        all_posts_data.append(post_info)
                        print(f"\n✅ Đã lấy bài viết số: {post_count} (ID: {post_id})")
                
                page_info = group_feed.get('page_info', {})
                has_next_page = page_info.get('has_next_page', False)
                current_cursor = page_info.get('end_cursor')
                
                if not has_next_page:
                    print("\n--- Đã quét hết tất cả các bài viết! ---")
                    break

            except Exception as e:
                print(f"\n❌ Đã có lỗi xảy ra khi gọi API: {e}")
                if 'response' in locals(): print("   Phản hồi từ server:", response.text)
                break
            
            time.sleep(random.randint(2, 4))

        print(f"\n🎉 HOÀN TẤT! Đã quét được tổng cộng {len(all_posts_data)} bài viết.")
        return all_posts_data

def main():
    cookie = "c_user=100090964675864; datr=NkeIaKCMoUJsraOmqu1pbJDn; dpr=1.25; fr=1OfWgsP80K2KsVTnq.AWejHqPTQGwyoLuGWw8Cb3MH4ZIQLaaiBw10eqKbYUaxHWdbKYE.BoitK6..AAA.0.0.BoitMo.AWcvNVlrrmPcUiCm0tgb0PdLzOE; locale=vi_VN; presence=C%7B%22t3%22%3A%5B%5D%2C%22utc3%22%3A1753928491366%2C%22v%22%3A1%7D; ps_l=1; ps_n=1; sb=W_J6aF-cqbqjMvg9UF83sbB7; wd=1041x945; xs=45%3AdEUi7a4-DeSXLw%3A2%3A1753928480%3A-1%3A-1;"
    target_group_id = "6540893992684260"
    max_posts_to_scan = 100
    
    try:
        scanner = FacebookGroupScanner(cookie, group_id=target_group_id)
        scanned_data = scanner.scan_posts(target_group_id, max_posts=max_posts_to_scan)
        if scanned_data:
            file_name = f"group_{target_group_id}_posts.json"
            print(f"\n💾 Đang lưu {len(scanned_data)} bài viết vào file '{file_name}'...")
            with open(file_name, 'w', encoding='utf-8') as f:
                json.dump(scanned_data, f, ensure_ascii=False, indent=4)
            print(f"✅ Đã lưu file thành công!")
    except Exception as e:
        print(f"\n❌ Đã xảy ra lỗi tổng thể. Lỗi: {e}")
    finally:
        print("\n--- Script đã kết thúc ---")

if __name__ == "__main__":
    main()