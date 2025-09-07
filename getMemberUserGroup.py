from curl_cffi import requests
import json
import time
import re
import random
import os

class FacebookGroupMemberFetcher:
    def __init__(self, Cookie, CacheFile="fb_tokens.json"):
        # ... (Phần này giữ nguyên không thay đổi)
        if not Cookie:
            raise ValueError("Cookie không được để trống!")
        self.Cookie = Cookie
        self.Session = requests.Session()
        self.CacheFile = CacheFile
        
        self.UserId = None
        self.Jazoest = None
        self.LsdToken = None
        self.DtsgToken = None
        
        self.BaseHeaders = {
            'accept': '*/*',
            'accept-language': 'vi,en;q=0.9',
            'content-type': 'application/x-www-form-urlencoded',
            'origin': 'https://www.facebook.com',
            'priority': 'u=1, i',
            'sec-ch-ua': '"Not)A;Brand";v="8", "Chromium";v="138", "Google Chrome";v="138"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-origin',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
            'Cookie': self.Cookie
        }
        
        
        print("🔄 BƯỚC 1: Xác thực và lấy Tokens...")
        if os.path.exists(self.CacheFile):
            os.remove(self.CacheFile)
            print("   - Đã xóa cache token cũ để làm mới.")

        self.GetTokens()
        self.SaveTokensToCache()
    
    def GetTokens(self):
        # ... (Phần này giữ nguyên không thay đổi)
        print("   - Đang tải trang chủ Facebook bằng curl_cffi để lấy token...")
        try:
            headers_for_html = self.BaseHeaders.copy()
            headers_for_html['accept'] = 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8'
            
            c_user_match = re.search(r'c_user=(\d+)', self.Cookie)
            self.UserId = c_user_match.group(1) if c_user_match else None
            if not self.UserId: raise Exception("Không tìm thấy 'c_user' trong cookie. Cookie không hợp lệ hoặc đã hết hạn.")
            print(f"   - ID người dùng được xác nhận: {self.UserId}")
            
            url = "https://www.facebook.com/"
            response = self.Session.get(url, headers=headers_for_html, impersonate="chrome110", timeout=20, allow_redirects=True)
            response.raise_for_status()
            HtmlContent = response.text
            
            if 'Đăng nhập hoặc đăng ký' in HtmlContent or 'login' in str(response.url):
                 raise Exception("Cookie không hợp lệ hoặc đã hết hạn. Facebook đã trả về trang đăng nhập. Vui lòng lấy lại cookie mới.")
            
            print(f"   - Đã nhận được trang chủ đã đăng nhập. Độ dài: {len(HtmlContent)} bytes")

            dtsg_match = re.search(r'name="fb_dtsg" value="([^"]+)"', HtmlContent) or re.search(r'"DTSGInitialData",\[\],{"token":"([^"]+)"', HtmlContent)
            self.DtsgToken = dtsg_match.group(1) if dtsg_match else None

            jazoest_match = re.search(r'name="jazoest" value="(\d+)"', HtmlContent) or re.search(r'jazoest=(\d+)', HtmlContent)
            self.Jazoest = jazoest_match.group(1) if jazoest_match else None
                
            lsd_match = re.search(r'"LSD",\[\],{"token":"([^"]+)"', HtmlContent)
            self.LsdToken = lsd_match.group(1) if lsd_match else None

            if not all([self.Jazoest, self.LsdToken, self.DtsgToken]):
                error_message = "Không thể lấy đủ các token:"
                if not self.DtsgToken: error_message += " DTSG"
                if not self.Jazoest: error_message += " Jazoest"
                if not self.LsdToken: error_message += " LSD"
                raise Exception(error_message + ". Cấu trúc trang có thể đã thay đổi.")
            
            print(f"✅ Lấy Token thành công.")
            
        except Exception as e:
            print(f"❌ Lỗi nghiêm trọng khi lấy token: {e}")
            raise

    def SaveTokensToCache(self):
        # ... (Phần này giữ nguyên không thay đổi)
        try:
            with open(self.CacheFile, 'w') as f: json.dump({'user_id': self.UserId, 'jazoest': self.Jazoest, 'lsd_token': self.LsdToken, 'dtsg_token': self.DtsgToken}, f)
            print("✅ Đã lưu token vào bộ nhớ đệm.")
        except: pass

    def get_group_members(self, group_id, limit=100): # <-- limit mặc định có thể để đây
        print(f"\n🔄 BƯỚC 2: Bắt đầu lấy thành viên từ nhóm {group_id}...")
        
        all_members, cursor, has_next_page = [], None, True
        DOC_ID_MEMBERS = "24178555205141107"

        while has_next_page and len(all_members) < limit:
            ### <<< THAY ĐỔI 1: Tăng số lượng mỗi lượt lấy từ 20 lên 100 ###
            variables = {"count": 100, "cursor": cursor, "id": group_id, "scale": 1}
            
            payload = {'av': self.UserId, '__user': self.UserId, 'fb_dtsg': self.DtsgToken, 'jazoest': self.Jazoest, 'lsd': self.LsdToken, 'fb_api_caller_class': 'RelayModern', 'fb_api_req_friendly_name': 'GroupsCometMembersPageNewMembersSectionRefetchQuery', 'variables': json.dumps(variables), 'doc_id': DOC_ID_MEMBERS}
            
            headers = self.BaseHeaders.copy()
            headers.update({'referer': f'https://www.facebook.com/groups/{group_id}/members', 'x-fb-lsd': self.LsdToken})

            try:
                print(f"   - Đang lấy trang dữ liệu... (Cursor: {str(cursor)[:15]}...)")
                response = self.Session.post("https://www.facebook.com/api/graphql/", data=payload, headers=headers, impersonate="chrome110")
                response.raise_for_status()
                
                first_line = response.text.split('\n')[0]
                data = json.loads(first_line)
                
                new_members_section = data.get('data', {}).get('node', {}).get('new_members')
                if not new_members_section:
                    print(f"❌ Không tìm thấy 'new_members'. Phản hồi: {first_line}")
                    break

                edges = new_members_section.get('edges', [])
                for edge in edges:
                    node = edge.get('node', {})
                    if node and len(all_members) < limit:
                        all_members.append({'id': node.get('id'), 'name': node.get('name'), 'url': node.get('url'), 'join_time_text': edge.get('join_status_text', {}).get('text'), 'bio': node.get('bio_text', {}).get('text') if node.get('bio_text') else ''})
                
                print(f"   - Lấy thành công {len(edges)} thành viên. Tổng số: {len(all_members)}/{limit}")

                page_info = new_members_section.get('page_info', {})
                has_next_page = page_info.get('has_next_page', False)
                cursor = page_info.get('end_cursor')

                if not has_next_page: print("✅ Đã lấy hết thành viên."); break
                time.sleep(random.randint(2, 4))

            except Exception as e:
                print(f"❌ Lỗi khi lấy dữ liệu: {e}"); print(f"   Phản hồi: {response.text}"); break

        print(f"\n🎉 HOÀN THÀNH: Đã lấy được {len(all_members)} thành viên.")
        return all_members[:limit]

if __name__ == "__main__":
    my_cookie = "c_user=100090964675864; datr=W_J6aLrNfhJzK-PRv_lb4ak8; fr=1kQXPHZ5tUf8GXRrI.AWdGVEmtlyqr3sRv2JJ6JLKEFNT1GEMasn2_mC2n-WBCI1BSnS8.Bohy6R..AAA.0.0.Bohy6R.AWcI2dIJMQwbTmNSWMlrIIf-qy4; locale=en_US; presence=C%7B%22t3%22%3A%5B%5D%2C%22utc3%22%3A1753692008089%2C%22v%22%3A1%7D; ps_l=1; ps_n=1; sb=W_J6aF-cqbqjMvg9UF83sbB7; wd=815x945; xs=39%3A4jejkBpn68OB7Q%3A2%3A1753492925%3A-1%3A-1%3A%3AAcUwMZm-_ufbkDeezP9rqHoW53pFWkJj-Ko1aU119w;" ### dán cookie vào đây ###
    target_group_id = "6540893992684260" ### Group ID ###

    if not my_cookie or not target_group_id:
        print("❌ Vui lòng điền đầy đủ thông tin!")
    else:
        try:
            fetcher = FacebookGroupMemberFetcher(my_cookie)
            
            ### <<< THAY ĐỔI 2: Tăng giới hạn tổng số thành viên lên 1000 ###
            members = fetcher.get_group_members(target_group_id, limit=50)
            
            if members:
                print(f"\n--- Đã lấy được {len(members)} thành viên ---")
                
                with open(f"members_{target_group_id}_{len(members)}.json", 'w', encoding='utf-8') as f:
                    json.dump(members, f, ensure_ascii=False, indent=4)
                print(f"\n✅ Đã lưu danh sách vào file members_{target_group_id}_{len(members)}.json")

        except Exception as e:
            print(f"\n❌ Đã xảy ra lỗi không xác định: {e}")



