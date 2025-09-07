# Cần cài đặt thư viện: pip install curl_cffi
from curl_cffi import requests
import json
import time
import re
import random
import os
import uuid

class FacebookPageReviewer:
    """
    Một lớp để tự động đăng đánh giá (recommendation) cho một trang Facebook.
    """
    def __init__(self, Cookie):
        if not Cookie:
            raise ValueError("Cookie không được để trống!")
        self.Cookie = Cookie
        self.Session = requests.Session()
        
        self.UserId = None
        self.Jazoest = None
        self.LsdToken = None
        self.DtsgToken = None
        
        # Headers cơ bản được lấy từ một yêu cầu thành công đã được xác thực
        self.BaseHeaders = {
            'accept': '*/*', 'accept-language': 'vi', 'content-type': 'application/x-www-form-urlencoded',
            'origin': 'https://www.facebook.com', 'priority': 'u=1, i',
            'sec-ch-ua': '"Not)A;Brand";v="8", "Chromium";v="138", "Google Chrome";v="138"',
            'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'empty', 'sec-fetch-mode': 'cors', 'sec-fetch-site': 'same-origin',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
            'Cookie': self.Cookie
        }
        
        print("🔄 BƯỚC 1: Xác thực và lấy Tokens...")
        self.GetTokens()
    
    def GetTokens(self):
        """Lấy các token (fb_dtsg, jazoest, lsd) từ trang chủ Facebook."""
        print("   - Đang tải trang chủ Facebook bằng curl_cffi để lấy token...")
        try:
            headers_for_html = self.BaseHeaders.copy()
            headers_for_html['accept'] = 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8'
            
            c_user_match = re.search(r'c_user=(\d+)', self.Cookie)
            self.UserId = c_user_match.group(1) if c_user_match else None
            if not self.UserId: raise Exception("Không tìm thấy 'c_user' trong cookie.")
            print(f"   - ID người dùng được xác nhận: {self.UserId}")
            
            url = "https://www.facebook.com/"
            response = self.Session.get(url, headers=headers_for_html, impersonate="chrome110", timeout=20, allow_redirects=True)
            response.raise_for_status()
            HtmlContent = response.text
            
            if 'Đăng nhập hoặc đăng ký' in HtmlContent or 'login' in str(response.url):
                 raise Exception("Cookie không hợp lệ hoặc đã hết hạn.")
            
            print(f"   - Đã nhận được trang chủ đã đăng nhập.")

            dtsg_match = re.search(r'name="fb_dtsg" value="([^"]+)"', HtmlContent) or re.search(r'"DTSGInitialData",\[\],{"token":"([^"]+)"', HtmlContent)
            self.DtsgToken = dtsg_match.group(1) if dtsg_match else None

            jazoest_match = re.search(r'name="jazoest" value="(\d+)"', HtmlContent) or re.search(r'jazoest=(\d+)', HtmlContent)
            self.Jazoest = jazoest_match.group(1) if jazoest_match else None
                
            lsd_match = re.search(r'"LSD",\[\],{"token":"([^"]+)"', HtmlContent)
            self.LsdToken = lsd_match.group(1) if lsd_match else None

            if not all([self.Jazoest, self.LsdToken, self.DtsgToken]):
                raise Exception("Không thể lấy đủ các token (DTSG, Jazoest, LSD).")
            
            print(f"✅ Lấy Token thành công: DTSG, Jazoest, LSD.")
            
        except Exception as e:
            print(f"❌ Lỗi nghiêm trọng khi lấy token: {e}")
            raise

    def post_page_review(self, page_id: str, page_name: str, review_text: str, privacy: str = "EVERYONE"):
        """Gửi một bài đánh giá/đề xuất đến một Fanpage cụ thể."""
        print(f"\n🔄 BƯỚC 2: Bắt đầu đăng đánh giá cho trang {page_id}...")
        
        API_FRIENDLY_NAME = "ComposerStoryCreateMutation"
        DOC_ID = "23954755010818727"

        current_timestamp_ms = str(int(time.time() * 1000))
        
        variables = {
            "input": {
                "composer_entry_point": "inline_composer", "composer_source_surface": "page_recommendation_tab",
                "idempotence_token": f"{str(uuid.uuid4())}_FEED", "source": "WWW",
                "audience": { "privacy": { "allow": [], "base_state": privacy, "deny": [], "tag_expansion_state": "UNSPECIFIED" } },
                "message": { "ranges": [], "text": review_text },
                "with_tags_ids": None, "text_format_preset_id": "0",
                "page_recommendation": { "page_id": page_id, "rec_type": "POSITIVE" },
                "logging": { "composer_session_id": str(uuid.uuid4()) },
                "navigation_data": {
                    "attribution_id_v2": f"ProfileCometReviewsTabRoot.react,comet.profile.reviews,via_cold_start,{current_timestamp_ms},727638,250100865708545,,"
                },
                "tracking": [None], "event_share_metadata": { "surface": "newsfeed" },
                "actor_id": self.UserId, "client_mutation_id": "1"
            },
            "feedLocation": "PAGE_SURFACE_RECOMMENDATIONS", "feedbackSource": 0, "focusCommentID": None,
            "gridMediaWidth": None, "groupID": None, "scale": 1, "privacySelectorRenderLocation": "COMET_STREAM",
            "checkPhotosToReelsUpsellEligibility": False, "renderLocation": "timeline", "useDefaultActor": False,
            "inviteShortLinkKey": None, "isFeed": False, "isFundraiser": False, "isFunFactPost": False, "isGroup": False,
            "isEvent": False, "isTimeline": True, "isSocialLearning": False, "isPageNewsFeed": False,
            "isProfileReviews": True, "isWorkSharedDraft": False, "hashtag": None, "canUserManageOffers": False,
            "__relay_internal__pv__CometUFIShareActionMigrationrelayprovider":True,"__relay_internal__pv__GHLShouldChangeSponsoredDataFieldNamerelayprovider":True,"__relay_internal__pv__GHLShouldChangeAdIdFieldNamerelayprovider":True,"__relay_internal__pv__CometUFI_dedicated_comment_routable_dialog_gkrelayprovider":False,"__relay_internal__pv__IsWorkUserrelayprovider":False,"__relay_internal__pv__CometUFIReactionsEnableShortNamerelayprovider":False,"__relay_internal__pv__FBReels_deprecate_short_form_video_context_gkrelayprovider":True,"__relay_internal__pv__FeedDeepDiveTopicPillThreadViewEnabledrelayprovider":False,"__relay_internal__pv__FBReels_enable_view_dubbed_audio_type_gkrelayprovider":False,"__relay_internal__pv__CometImmersivePhotoCanUserDisable3DMotionrelayprovider":False,"__relay_internal__pv__WorkCometIsEmployeeGKProviderrelayprovider":False,"__relay_internal__pv__IsMergQAPollsrelayprovider":False,"__relay_internal__pv__FBReelsMediaFooter_comet_enable_reels_ads_gkrelayprovider":True,"__relay_internal__pv__StoriesArmadilloReplyEnabledrelayprovider":True,"__relay_internal__pv__FBReelsIFUTileContent_reelsIFUPlayOnHoverrelayprovider":True,"__relay_internal__pv__GHLShouldChangeSponsoredAuctionDistanceFieldNamerelayprovider":False
        }
        
        # *** THAY ĐỔI QUAN TRỌNG NHẤT ***
        # Xây dựng lại payload với các trường tĩnh đã được xác định là cần thiết.
        payload = {
            'av': self.UserId, '__user': self.UserId, '__a': '1', '__aaid': '0',
            '__req': '17', # Giữ giá trị mẫu
            '__hs': '20294.HYP:comet_pkg.2.1...0', # Giá trị mẫu
            'dpr': '1',
            '__ccg': 'MODERATE',
            '__rev': '1025141148', # Giữ giá trị mẫu
            '__hsi': '7530914211790245935', # Giữ giá trị mẫu
            '__comet_req': '15',
            'fb_dtsg': self.DtsgToken,
            'jazoest': self.Jazoest,
            'lsd': self.LsdToken,
            '__spin_r': '1025141148', # Giữ giá trị mẫu
            '__spin_b': 'trunk',
            '__spin_t': str(int(time.time())),
            '__crn': 'comet.fbweb.CometProfileReviewsTabRoute', # Trường quan trọng
            'fb_api_caller_class': 'RelayModern',
            'fb_api_req_friendly_name': API_FRIENDLY_NAME,
            'variables': json.dumps(variables),
            'doc_id': DOC_ID,
            'server_timestamps': 'true'
        }
        
        headers = self.BaseHeaders.copy()
        headers['x-fb-lsd'] = self.LsdToken
        headers['referer'] = f'https://www.facebook.com/{page_name}/reviews'
        
        try:
            print("   - Đang gửi yêu cầu (phiên bản cuối cùng: giả lập chính xác)...")
            url = "https://www.facebook.com/api/graphql/"
            response = self.Session.post(url, data=payload, headers=headers, impersonate="chrome110")
            response.raise_for_status()

            first_line = response.text.split('\n')[0]
            data = json.loads(first_line)

            if data.get('data') and data['data'].get('composer_story_create') and data['data']['composer_story_create'].get('story'):
                post_id = data['data']['composer_story_create']['story'].get('id')
                print(f"✅ Đăng đánh giá thành công! Post ID: {post_id}")
                return {"success": True, "post_id": post_id}
            else:
                print("❌ Đăng đánh giá thất bại. Phản hồi không chứa dữ liệu thành công.")
                print(f"   Phản hồi từ Facebook: {first_line}")
                return {"success": False, "response": data}

        except Exception as e:
            print(f"❌ Lỗi nghiêm trọng khi gửi yêu cầu đăng bài: {e}")
            try: print(f"   Nội dung phản hồi: {response.text}")
            except: pass
            return {"success": False, "error": str(e)}

        
if __name__ == "__main__":
    # === PHẦN THÔNG TIN CẦN ĐIỀN ===
    my_cookie = "c_user=100090556629283; datr=KW8kZzGcYpzWzHbblv7XeN8D; dpr=1.25; fr=16mcYoo1XsxbBAYDy.AWeq80fIz2Csc1DB-LNBBTU5wkuVyBHVrQeuquVltm9vX1pY2_w.BogzGG..AAA.0.0.BogzGG.AWd3WiC2sk1hV7fETfXJWyBgnoE; presence=C%7B%22t3%22%3A%5B%5D%2C%22utc3%22%3A1753428357265%2C%22v%22%3A1%7D; ps_l=1; ps_n=1; sb=KW8kZ-tmvVVaIYZ4mmF_qxOo; wd=1029x945; xs=22%3AC19xlzm1kaQVxA%3A2%3A1752829544%3A-1%3A-1%3A%3AAcWSGFiKpkSWc3mhrnBxtB0Y6-H6TKyCa7z0T06dgw;"  # << Dán cookie của bạn vào đây

    target_page_id = "126723605394130"  ### id của page
    target_page_name = "scapbotvn" ### tên của page
    review_content = "Dịch vụ ở đây rất tuyệt vời và chuyên nghiệp. Sản phẩm chất lượng cao, nhân viên tư vấn nhiệt tình. Tôi rất hài lòng và chắc chắn sẽ quay lại!" ### đánh giá page
    
    if not all([my_cookie, target_page_id, target_page_name, review_content]):
        print("❌ Vui lòng điền đầy đủ thông tin vào các biến trong phần __main__")
    else:
        try:
            reviewer = FacebookPageReviewer(my_cookie)
            result = reviewer.post_page_review(target_page_id, target_page_name, review_content, privacy="EVERYONE")
            
            print("\n--- TÓM TẮT KẾT QUẢ ---")
            if result.get("success"):
                print("Trạng thái: THÀNH CÔNG")
                print(f"ID Bài đăng: {result.get('post_id')}")
            else:
                print("Trạng thái: THẤT BẠI")
                if result.get("error"):
                    print(f"Lý do: {result.get('error')}")
                elif result.get("response"):
                    print(f"Phản hồi chi tiết: {json.dumps(result.get('response'), indent=2)}")

        except Exception as e:
            print(f"\n❌ ĐÃ XẢY RA LỖI TỔNG THỂ TRONG QUÁ TRÌNH THỰC THI: {e}")