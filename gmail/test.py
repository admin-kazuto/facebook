# test.py

import asyncio
import re
import random
import string
import secrets
import os
from unidecode import unidecode
from playwright.async_api import async_playwright, TimeoutError, Page
from playwright_stealth import Stealth

# ==============================================================================
# --- SỬ DỤNG PROFILE CHROME ĐÃ ĐƯỢC CÀI ĐẶT EXTENSION SẴN ---
PROFILE_DIR = "./chrome_profile_for_automation" 
# ==============================================================================

# --- CẤU HÌNH: GIẢ LẬP TRÌNH DUYỆT MÁY TÍNH (DESKTOP) ---
DESKTOP_CHROME_CONFIG = {
    "user_agent": 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
    "viewport": None, # Để --start-maximized quyết định kích thước
    "is_mobile": False,
    "has_touch": False,
    "locale": 'vi-VN',
    "timezone_id": 'Asia/Ho_Chi_Minh',
    "permissions": ['geolocation'],
    "color_scheme": 'dark',
}

# --- DANH SÁCH HỌ VÀ TÊN ---
LIST_HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ", "Đặng", "Bùi", "Đỗ", "Hồ", "Ngô", "Dương"]
LIST_TEN = ["An", "Bình", "Cường", "Dũng", "Giang", "Hải", "Hùng", "Khoa", "Lan", "Minh", "Nam", "Oanh", "Phong", "Quang", "Sơn"]

# --- DỮ LIỆU NGÀY SINH VÀ GIỚI TÍNH ---
THANG_31_NGAY = [1, 3, 5, 7, 8, 10, 12]
GIOI_TINH_OPTIONS = ["Nữ", "Nam", "Không muốn trả lời"]

def get_random_proxy_from_file(filename='proxy.txt'):
    if not os.path.exists(filename):
        print(f"Tệp '{filename}' không tồn tại. Chạy không có proxy.")
        return None
    with open(filename, 'r') as f:
        proxies = [line.strip() for line in f if line.strip()]
    if not proxies:
        print(f"Tệp '{filename}' trống. Chạy không có proxy.")
        return None
    chosen_proxy = random.choice(proxies)
    print(f"Đã chọn proxy ngẫu nhiên từ tệp: {chosen_proxy}")
    return chosen_proxy

def parse_proxy(proxy_string):
    if not proxy_string: return None
    parts = proxy_string.split(':')
    proxy_dict = {}
    if len(parts) == 4:
        host, port, username, password = parts
        proxy_dict["server"] = f"http://{host}:{port}"
        proxy_dict["username"] = username
        proxy_dict["password"] = password
    elif len(parts) >= 2:
        host, port = proxy_string.rsplit(':', 1)
        server_url = f"http://[{host}]:{port}" if ':' in host else f"http://{host}:{port}"
        proxy_dict["server"] = server_url
    else:
        return None
    return proxy_dict

def generate_password(length=10):
    alphabet = string.ascii_letters + string.digits + string.punctuation
    return ''.join(secrets.choice(alphabet) for i in range(length))

async def solve_captcha_if_present(page: Page):
    """Kiểm tra và giải reCAPTCHA bằng Buster nếu nó xuất hiện."""
    try:
        print("Đang kiểm tra sự xuất hiện của reCAPTCHA...")
        captcha_frame_locator = page.frame_locator('iframe[title="reCAPTCHA"]')
        await captcha_frame_locator.get_by_text("Privacy").wait_for(state="visible", timeout=10000)
        
        print("Phát hiện reCAPTCHA! Đang tìm nút giải của Buster...")
        buster_button = captcha_frame_locator.locator('.rc-button.buster-button')
        await buster_button.wait_for(state="visible")
        
        print("Đã tìm thấy nút Buster, đang nhấp để giải...")
        await buster_button.click()
        
        print("Buster đang giải... Đợi tối đa 60 giây.")
        await captcha_frame_locator.locator('body').wait_for(state='hidden', timeout=60000)
        print("Captcha dường như đã được giải thành công!")
    except TimeoutError:
        print("Không tìm thấy reCAPTCHA trong thời gian chờ.")
    except Exception as e:
        print(f"Lỗi trong quá trình giải captcha: {e}")

async def handle_google_sorry_page(page: Page):
    if "google.com/sorry" in page.url:
        print("!!! PHÁT HIỆN TRANG CHẶN CỦA GOOGLE !!!")
        print("Proxy của bạn có thể có độ tin cậy thấp.")
        
        print("Đang vô hiệu hóa Content Security Policy để cho phép extension hoạt động...")
        await page.set_bypass_csp(True)
        
        print("Đang tải lại trang...")
        await page.reload()
        await page.wait_for_load_state("networkidle")
        
        print("Đã tải lại trang. Bây giờ sẽ thử giải captcha bằng Buster...")
        await solve_captcha_if_present(page)
        await page.wait_for_timeout(3000)
        return True
    return False

async def main():
    async with async_playwright() as p:
        proxy_string_from_file = get_random_proxy_from_file()
        proxy_config = parse_proxy(proxy_string_from_file)
        
        if not os.path.exists(PROFILE_DIR):
            print(f"Lỗi: Không tìm thấy thư mục profile '{PROFILE_DIR}'.")
            print("Vui lòng chạy file 'setup_profile.py' trước để tạo profile và cài đặt extension.")
            return

        context = await p.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            headless=False,
            proxy=proxy_config,
            ignore_default_args=True,
            args=[
                "--start-maximized",
                "--no-first-run",
                "--disable-infobars",
                "--disable-blink-features=AutomationControlled"
            ],
            **DESKTOP_CHROME_CONFIG
        )
        
        stealth = Stealth()
        await stealth.apply_stealth_async(context)
        
        page = context.pages[0]
        
        try:
            # --- BƯỚC XÁC MINH PROFILE ---
            print(">>> ĐANG KIỂM TRA PROFILE <<<")
            print("Truy cập chrome://extensions để xác minh...")
            await page.goto("chrome://extensions")
            await page.screenshot(path="profile_check.png")
            print(">>> Đã lưu ảnh chụp tại 'profile_check.png'. <<<")
            await page.wait_for_timeout(3000)

            # --- WARM-UP TRÊN GIAO DIỆN DESKTOP ---
            print('Đang truy cập google.com với profile đã chuẩn bị...')
            await page.goto("https://www.google.com/")
            await handle_google_sorry_page(page)

            print("Đang tìm kiếm 'gmail'...")
            search_box = page.get_by_role("textbox", name=re.compile("Tìm kiếm|Search", re.IGNORECASE))
            await search_box.click()
            await search_box.press_sequentially("gmail", delay=random.randint(100, 250))
            await page.keyboard.press("Enter")
            
            await page.wait_for_load_state("networkidle")
            await handle_google_sorry_page(page)
            print("Đang tìm liên kết đến Gmail...")
            gmail_link = page.get_by_role("link", name=re.compile("gmail", re.IGNORECASE)).filter(has=page.locator('h3'))
            await gmail_link.first.click()

            # --- QUY TRÌNH TẠO TÀI KHOẢN (GIAO DIỆN DESKTOP) ---
            await page.wait_for_load_state("domcontentloaded")
            print("Đã vào trang Gmail. Bắt đầu quy trình tạo tài khoản...")
            
            await page.get_by_text("Tạo tài khoản", exact=True).click()
            await page.get_by_text("Dành cho mục đích cá nhân của tôi", exact=True).click()
            
            await page.wait_for_selector('input[name="firstName"]')
            random_ho = random.choice(LIST_HO)
            random_ten = random.choice(LIST_TEN)
            await page.get_by_role("textbox", name="Họ").press_sequentially(random_ho, delay=random.randint(50, 150))
            await page.get_by_role("textbox", name="Tên (không bắt buộc)").press_sequentially(random_ten, delay=random.randint(50, 150))
            await page.get_by_role("button", name="Tiếp theo").click()
            
            await page.wait_for_selector('select[aria-label="Tháng"]')
            random_year = random.randint(1985, 2005)
            random_month = random.randint(1, 12)
            max_day = 30
            if random_month in THANG_31_NGAY: max_day = 31
            elif random_month == 2: max_day = 29 if (random_year % 4 == 0 and random_year % 100 != 0) or (random_year % 400 == 0) else 28
            random_day = random.randint(1, max_day)
            await page.get_by_role("textbox", name="Ngày").press_sequentially(str(random_day), delay=random.randint(50, 120))
            await page.get_by_role("textbox", name="Năm").press_sequentially(str(random_year), delay=random.randint(50, 120))
            await page.locator('select[aria-label="Tháng"]').select_option(str(random_month))
            await page.locator('select[aria-label="Giới tính"]').select_option(label=random.choice(GIOI_TINH_OPTIONS))
            await page.get_by_role("button", name="Tiếp theo").click()
            print("Đã điền xong thông tin cơ bản.")

            await page.wait_for_load_state("networkidle")
            create_own_radio = page.get_by_role("radio", name="Tạo địa chỉ Gmail của riêng bạn")
            if await create_own_radio.is_visible(timeout=5000):
                await create_own_radio.click()
                username_textbox = page.get_by_role("textbox", name="Tạo một địa chỉ Gmail")
            else:
                username_textbox = page.get_by_role("textbox", name="Tên người dùng")

            await username_textbox.wait_for(state="visible")
            base_ten = unidecode(random_ten).lower()
            base_ho = unidecode(random_ho).lower()
            
            while True:
                new_username = f"{base_ten}{base_ho}{random.randint(100, 9999)}"
                print(f"Đang thử username: {new_username}")
                await username_textbox.press_sequentially(new_username, delay=random.randint(40, 100))
                await page.get_by_role("button", name="Tiếp theo").click()
                try:
                    await page.get_by_text("Tên người dùng đó đã được sử dụng").wait_for(state="visible", timeout=2000)
                    print("Username đã tồn tại, thử lại...")
                except TimeoutError:
                    print(f"Thành công! Username '{new_username}' đã được chấp nhận.")
                    break

            await page.wait_for_selector('input[name="Passwd"]')
            password_textbox = page.get_by_label("Mật khẩu", exact=True)
            confirm_textbox = page.get_by_label("Xác nhận", exact=True)
            new_password = generate_password(10)
            print(f"Mật khẩu ngẫu nhiên được tạo: {new_password}")
            await password_textbox.press_sequentially(new_password, delay=random.randint(50, 150))
            await confirm_textbox.press_sequentially(new_password, delay=random.randint(50, 150))
            await page.get_by_role("button", name="Tiếp theo").click()
            print("Đã điền mật khẩu và nhấn Tiếp theo.")
            
            await solve_captcha_if_present(page)

        except Exception as e:
            print(f"Lỗi: {e}")
            await page.screenshot(path="error_screenshot.png")
            # Không đóng trình duyệt khi có lỗi trong chế độ debug
            # await context.close()
            return
        
        print('Hoàn thành!')
        # Không cần pause ở đây, chế độ debug sẽ giữ trình duyệt mở
        # await context.close()

if __name__ == "__main__":
    asyncio.run(main())