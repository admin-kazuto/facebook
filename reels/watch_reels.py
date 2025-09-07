# run_reels_viewer.py

import json
import time
import random

# Quan trọng: Nhập khẩu class từ file bạn đã tạo
from Login_cookie import FacebookCookieLogin 

class ReelsViewer:
   
    def __init__(self, session, tokens):
        self.session = session
        self.tokens = tokens
        self.graphql_url = "https://www.facebook.com/api/graphql/"

    def _send_watch_time_event(self, video_id, watch_time_sec):
      
        doc_id = "7919991238031338" 

        # tracking data là phần phức tạp nhất để giả lập.
        # Ở đây chúng ta chỉ dùng một phiên bản rất đơn giản.
        tracking_json = json.dumps([
            {
                "story_id": video_id,
                # ... và rất nhiều thông số khác mà trình duyệt thật sẽ gửi đi
            }
        ])

        variables = {
            "isReels": True,
            "watchTime": watch_time_sec,
            "videoID": video_id,
            "playerVersion": "stable",
            "viewerCoordinates": None,
            "tracking": tracking_json
            # ... có thể có nhiều trường khác
        }

        form_data = {
            'fb_dtsg': self.tokens['fb_dtsg'],
            'jazoest': self.tokens['jazoest'],
            'variables': json.dumps(variables),
            'doc_id': doc_id,
            # Các tham số khác có thể cần thiết
            '__user': self.tokens['__user'],
            '__a': '1',
            '__req': random.choice(['a', 'b', 'c', 'd', 'e', 'f', 'g']), # Tăng tính ngẫu nhiên
            '__spin_t': str(int(time.time())),
        }
        
        try:
            response = self.session.post(self.graphql_url, data=form_data, timeout=15)
            response.raise_for_status()
            # print(f"  - Gửi sự kiện xem {watch_time_sec}s thành công.")
            return True
        except Exception as e:
            # print(f"  - Lỗi khi gửi sự kiện xem: {e}")
            return False

    def watch_reel(self, video_id, total_watch_duration_sec):
        """
        Giả lập xem một video Reels trong một khoảng thời gian nhất định.
        """
        print(f"\n▶️ Bắt đầu xem video có ID: {video_id} trong {total_watch_duration_sec} giây.")
        
        # Facebook thường tính view sau 3s, nên gửi một request ở mốc này là quan trọng.
        initial_watch_time = 3
        if self._send_watch_time_event(video_id, watch_time_sec=initial_watch_time):
             print(f"   - Mốc 3 giây: Đã gửi sự kiện, lượt xem có thể đã được tính.")
        
        time.sleep(initial_watch_time)

        # Giả lập xem tiếp cho đến hết thời gian
        remaining_time = total_watch_duration_sec - initial_watch_time
        if remaining_time > 0:
            print(f"   - Tiếp tục xem trong {remaining_time} giây nữa...")
            time.sleep(remaining_time)
            # Gửi một sự kiện cuối cùng báo cáo tổng thời gian đã xem
            self._send_watch_time_event(video_id, watch_time_sec=total_watch_duration_sec)

        print(f"✅ Đã xem xong video {video_id}.")


# --- Chương trình chính ---
if __name__ == "__main__":
    MY_COOKIE = "c_user=100090584619890; datr=NJJFaKAIpf09usS_2-nZgeKX; fr=1nUvpFSlMX9gHsNLY.AWfUMVXd3kWJ734mazzy56cqnSiQwHKJuPHuB4Ib4bnJGOufCkA.Boead8..AAA.0.0.BokdHP.AWfZPZGL14Tpof3ITPFU1gT_1Tw; locale=en_US; presence=C%7B%22t3%22%3A%5B%5D%2C%22utc3%22%3A1754386899885%2C%22v%22%3A1%7D; ps_l=1; ps_n=1; sb=NJJFaDSf1oSxmjnpric-gujb; wd=1920x327; xs=22%3AllMBzPqbQd4UBw%3A2%3A1754386896%3A-1%3A-1;"


    login_manager = FacebookCookieLogin(MY_COOKIE)
    tokens = login_manager.login_and_get_tokens()

    if tokens:
        print("\n--- Bắt đầu quy trình xem Reels ---")
        
        authenticated_session = login_manager.session 
        
        viewer = ReelsViewer(authenticated_session, tokens)
        
        target_video_id = "122172168368565529" 
        
        viewer.watch_reel(video_id=target_video_id, total_watch_duration_sec=30)

    else:
        print("\nĐăng nhập thất bại. Không thể tiếp tục.")