# setup_profile.py

import asyncio
from playwright.async_api import async_playwright

# Đường dẫn đến thư mục mà chúng ta sẽ lưu profile Chrome vĩnh viễn
PROFILE_DIR = "./chrome_profile_for_automation"

async def main():
    async with async_playwright() as p:
        print(">>> ĐANG KHỞI CHẠY CHROME ĐỂ CÀI ĐẶT EXTENSION BẰNG TAY <<<")
        
        # --- SỬA LỖI "INSTALLATION IS NOT ENABLED" BẰNG CÁCH BỎ QUA ARGS MẶC ĐỊNH ---
        context = await p.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            headless=False,
            # Bỏ qua các tham số mặc định của Playwright có thể gây ra lỗi
            ignore_default_args=True,
            # Cung cấp một bộ tham số cơ bản để trình duyệt hoạt động
            args=[
                "--start-maximized",
                "--no-first-run",
                "--disable-infobars", # Ẩn thanh thông báo "Chrome is being controlled..."
                "--disable-blink-features=AutomationControlled" # Cố gắng ẩn dấu hiệu tự động hóa
            ]
        )
        
        if context.pages:
            page = context.pages[0]
        else:
            page = await context.new_page()

        await page.goto("https://chrome.google.com/webstore/category/extensions")
        
        print("\n>>> HÀNH ĐỘNG CỦA BẠN: <<<")
        print("1. Một cửa sổ Chrome vừa mở ra, đang ở trang Chrome Web Store.")
        print("2. Hãy tìm và cài đặt BẰNG TAY các extension bạn muốn (Buster, uBlock...).")
        print("3. Sau khi cài xong, hãy nhấp vào nút puzzle (🧩) và ghim (📌) chúng lên thanh công cụ.")
        print("4. ĐÓNG CỬA SỔ TRÌNH DUYỆT BẰNG TAY KHI BẠN ĐÃ XONG.")
        print("   (Kịch bản sẽ đợi bạn vô thời hạn).")
        
        await context.wait_for_event("close", timeout=0)
        
        print("\n>>> Đã lưu profile với các extension. Bây giờ bạn có thể chạy file test.py. <<<")

if __name__ == "__main__":
    asyncio.run(main())