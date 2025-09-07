import re
import json
import sys
from datetime import date
from curl_cffi import requests as curl_requests
from bs4 import BeautifulSoup


def get_info_final_version(cookie, target_id):
    """
    Sử dụng phương pháp kết hợp đã được xác minh:
    1. Lấy và làm sạch tên từ thẻ h1 của HTML.
    2. Lấy các thông tin còn lại từ khối JSON được tải trước.
    """
    print("🔄 Đang khởi tạo phiên làm việc...")

    session = curl_requests.Session(impersonate="chrome110")
    session.headers.update(
        {
            "Cookie": cookie,
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif/image/webp,image/apng,*/*;q=0.8",
            "Accept-Language": "vi",
        }
    )

    try:
        # --- BƯỚC 1: LẤY MÃ HTML CHỨA TOÀN BỘ DỮ LIỆU ---
        target_url = (
            f"https://www.facebook.com/{target_id}/about_contact_and_basic_info"
        )
        print(f"🚀 Bước 1: Truy cập '{target_url}' để lấy HTML...")

        response = session.get(target_url, timeout=30)
        response.raise_for_status()
        html_content = response.text

        if "login" in str(response.url).lower():
            raise Exception("Cookie không hợp lệ hoặc đã hết hạn.")
        print("   - Lấy HTML thành công!")

        # --- BƯỚC 2: TRÍCH XUẤT VÀ LÀM SẠCH TÊN ---
        print("\n Bước 2: Trích xuất tên từ thẻ h1...")
        soup = BeautifulSoup(html_content, "lxml")
        name_tag = soup.find("h1")
        raw_name = name_tag.get_text(strip=True) if name_tag else "Không tìm thấy"

        # Làm sạch tên, loại bỏ "Tài khoản đã xác minh"
        if "Tài khoản đã xác minh" in raw_name:
            name = raw_name.replace("Tài khoản đã xác minh", "").strip()
        else:
            name = raw_name

        if name != "Không tìm thấy":
            print(f"   - Lấy tên thành công: {name}")
        else:
            print("   - Không tìm thấy thẻ h1 chứa tên.")

        # --- BƯỚC 3: TÌM KIẾM VÀ PHÂN TÍCH KHỐI JSON ---
        # (Logic này đã được chứng minh là đúng, giữ nguyên)
        print("\n Bước 3: Tìm khối JSON chứa thông tin liên hệ...")

        json_strings = re.findall(
            r'<script type="application/json".*?>(.*?)</script>', html_content
        )
        if not json_strings:
            raise Exception("Không tìm thấy bất kỳ khối JSON nào trong các thẻ script.")

        print(f"   - Tìm thấy {len(json_strings)} khối JSON tiềm năng. Bắt đầu quét...")

        data_to_parse = None
        for json_str in json_strings:
            if '"profile_fields"' in json_str and (
                '"about_contact_info"' in json_str or '"basic_info"' in json_str
            ):
                try:
                    data = json.loads(json_str)
                    data_to_parse = data
                    print("   - Đã tìm thấy khối JSON chứa thông tin!")
                    break
                except json.JSONDecodeError:
                    continue

        phone, email, birthday_str, birthyear_str = ("Không tìm thấy",) * 4
        if data_to_parse:
            try:
                inner_modules = data_to_parse["require"][0][3][0]["__bbox"]["require"]
                for module in inner_modules:
                    if (
                        isinstance(module, list)
                        and len(module) > 1
                        and module[0] == "RelayPrefetchedStreamCache"
                    ):
                        payload = module[3][1]["__bbox"]["result"]["data"]
                        all_fields = payload["user"]["about_app_sections"]["nodes"][0][
                            "activeCollections"
                        ]["nodes"][0]["style_renderer"]["profile_field_sections"]

                        for section in all_fields:
                            if (
                                section.get("field_section_type")
                                == "about_contact_info"
                            ):
                                nodes = section.get("profile_fields", {}).get(
                                    "nodes", []
                                )
                                phone = next(
                                    (
                                        i["title"]["text"]
                                        for i in nodes
                                        if i.get("field_type") == "other_phone"
                                    ),
                                    phone,
                                )
                                email = next(
                                    (
                                        i["title"]["text"]
                                        for i in nodes
                                        if i.get("field_type") == "email"
                                    ),
                                    email,
                                )
                            elif section.get("field_section_type") == "basic_info":
                                nodes = section.get("profile_fields", {}).get(
                                    "nodes", []
                                )
                                birthday_str = next(
                                    (
                                        i["title"]["text"]
                                        for i in nodes
                                        if i.get("group_key") == "birthday"
                                        and "tháng" in i["title"]["text"]
                                    ),
                                    birthday_str,
                                )
                                birthyear_str = next(
                                    (
                                        i["title"]["text"]
                                        for i in nodes
                                        if i.get("group_key") == "birthday"
                                        and "tháng" not in i["title"]["text"]
                                    ),
                                    birthyear_str,
                                )
                        break
            except (KeyError, IndexError, TypeError):
                print(
                    "   -   Cấu trúc JSON không chứa thông tin chi tiết (có thể do quyền riêng tư)."
                )

        # --- BƯỚC 4: TỔNG HỢP VÀ HIỂN THỊ KẾT QUẢ ---
        age = "Không thể tính"
        if birthday_str != "Không tìm thấy" and birthyear_str != "Không tìm thấy":
            try:
                d_m = birthday_str.replace("tháng ", "/").split("/")
                birth_date = date(int(birthyear_str), int(d_m[1]), int(d_m[0]))
                today = date.today()
                age = str(
                    today.year
                    - birth_date.year
                    - ((today.month, today.day) < (birth_date.month, birth_date.day))
                )
            except Exception:
                age = "Lỗi định dạng"

        print("\n" + "-" * 30)
        print("KẾT QUẢ CUỐI CÙNG:")
        print(f"   - Tên đầy đủ: {name}")
        print(f"   - Ngày sinh: {birthday_str}, {birthyear_str}")
        print(f"   - Tuổi (tính đến hôm nay): {age}")
        print(f"   - Số điện thoại: {phone}")
        print(f"   - Email: {email}")
        print("-" * 30)

    except Exception as e:
        print(f"Đã xảy ra lỗi: {e}")
    finally:
        session.close()
        print("\nĐã đóng session.")


if __name__ == "__main__":
    my_cookie = "datr=rtAFaGV42x6O2U2OWplw3eyT; sb=rtAFaAgZtOoXJtwlQF7MrJl7; ps_l=1; ps_n=1; pas=100069645502749%3AbiKjJBvs2T; wl_cbv=v2%3Bclient_version%3A2872%3Btimestamp%3A1752668499; c_user=100069645502749; dpr=1.25; presence=C%7B%22t3%22%3A%5B%5D%2C%22utc3%22%3A1757123343834%2C%22v%22%3A1%7D; wd=1325x945; fr=18fCZLvVZQXgt5Ox3.AWekn0pYkOl4ra-WQaGeSjzkjd0oGqKp8_FqK2S3_stkIvE30kE.Bou5VE..AAA.0.0.Bou5VE.AWcaw75mOjLYOas5QM5gT8HH3vo; xs=29%3A_AMp_N9S0Unr6w%3A2%3A1755923504%3A-1%3A-1%3A%3AAcX0z4tzGtiapUxI9jUNNcd8hJcUDpYrjjViwTT3ywo"

    # Thay đổi ID ở đây để kiểm tra các profile khác nhau
    target_user_id = "100012914137003"

    if "PASTE_YOUR" in my_cookie:
        print("Lỗi: Bạn chưa cung cấp cookie.")
        sys.exit()

    get_info_final_version(my_cookie, target_user_id)
