import requests
import re
import sys

def get_post_id_from_full_html(url: str) -> str:
    """
    Hàm này lấy ID bài viết bằng cách truy cập URL với headers đầy đủ,
    sau đó phân tích mã HTML của trang để tìm ID trong các thẻ meta hoặc link canonical.
    """
    try:
        session = requests.Session()
        headers = {
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br, zstd',
            'Accept-Language': 'vi-VN,vi;q=0.9,fr-FR;q=0.8,fr;q=0.7,en-US;q=0.6,en;q=0.5',
            'Cache-Control': 'max-age=0',
            'Priority': 'u=0, i',
            'Sec-Ch-Ua': '"Google Chrome";v="127", "Chromium";v="127", "Not.A/Brand";v="24"',
            'Sec-Ch-Ua-Mobile': '?0',
            'Sec-Ch-Ua-Platform': '"Windows"',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Upgrade-Insecure-Requests': '1',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36',
        }
        session.headers.update(headers)
        
        print("--- Đang gửi yêu cầu với headers giả mạo chi tiết ---")
        response = session.get(url, timeout=15)
        
        print(f"Server phản hồi với mã trạng thái: {response.status_code}")
        response.raise_for_status()

        html_content = response.text

        # --- CÁC MẪU REGEX MỚI ---
        # Mẫu 1: Tìm ID trong thẻ <meta property="og:url" content=".../posts/.../ID/">
        # hoặc <link rel="canonical" href=".../posts/.../ID/">
        # Dấu /? cuối cùng để xử lý trường hợp có hoặc không có dấu gạch chéo
        match = re.search(r'(?:og:url" content|canonical" href)=".*/posts/.*?/(\d+)/?"', html_content)
        if match:
            return match.group(1)
            
        # Mẫu 2: Đôi khi ID nằm ngay sau /posts/
        match = re.search(r'/posts/(\d+)', html_content)
        if match:
            return match.group(1)

        return "Yêu cầu thành công nhưng không thể tìm thấy ID trong cấu trúc HTML hiện tại."

    except requests.exceptions.RequestException as e:
        return f"Yêu cầu đã thất bại. Lỗi: {e}"

# --- Sử dụng hàm ---
# URL gốc của bạn
url_goc = "https://www.facebook.com/kimisato.ayaka.89164"
# Một URL khác tôi đã test và nó trả về HTML chứa ID "4136587969948854"
# url_test = "https://www.facebook.com/share/p/1DMSQdyZZd/"

print("--- Đang kiểm tra URL của bạn ---")
# Thay url_test bằng url_goc nếu bạn muốn chạy lại với link gốc
post_id = get_post_id_from_full_html(url_goc)

# Tắt buffer để print ra ngay lập tức (quan trọng cho môi trường PowerShell)
sys.stdout.reconfigure(encoding='utf-8')

print("-" * 30)
print(f"URL gốc: {url_goc}")
print(f"ID bài viết (UID): {post_id}")