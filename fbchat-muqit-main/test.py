# --- File: FacebookClient.py ---
# PHIÊN BẢN HOÀN CHỈNH: Sửa lỗi logic và gửi gói CONNECT thật sự sau khi SUBACK.

import asyncio
import re
import sys
import platform
import random
import json
import struct
from datetime import datetime

# Chỉ áp dụng giải pháp nếu chạy trên Windows để tương thích tốt hơn
if platform.system() == "Windows":
    print("Phát hiện hệ điều hành Windows. Áp dụng chính sách SelectorEventLoop.")
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

import websockets
from websockets.exceptions import InvalidHandshake, ConnectionClosed
from websockets.client import ClientConnection
from curl_cffi import requests as curl_requests
from typing import Optional, Dict

# ========================================================================
# LỚP PHÂN TÍCH MQTT (Đã cải tiến để đọc CONNACK)
# ========================================================================
class MqttPacketAnalyzer:
    PACKET_TYPES = { 1: "CONNECT", 2: "CONNACK", 3: "PUBLISH", 4: "PUBACK", 5: "PUBREC", 6: "PUBREL", 7: "PUBCOMP", 8: "SUBSCRIBE", 9: "SUBACK", 10: "UNSUBSCRIBE", 11: "UNSUBACK", 12: "PINGREQ", 13: "PINGRESP", 14: "DISCONNECT" }
    @staticmethod
    def analyze(data: bytes, source: str):
        if not data: return
        try:
            fixed_header = data[0]
            packet_type_code = (fixed_header & 0b11110000) >> 4
            packet_type_name = MqttPacketAnalyzer.PACKET_TYPES.get(packet_type_code, "UNKNOWN")
            print("\n" + "-"*15 + f" 🕵️  PHÂN TÍCH GÓI TIN ({source}) " + "-"*15)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Nguồn: {source}")
            print(f"Kích thước: {len(data)} bytes")
            print(f"Dữ liệu (hex): {data.hex(' ')}")
            print(f"Loại gói tin: {packet_type_name} (Code: {packet_type_code})")
            
            # Phân tích chi tiết hơn cho các gói tin quan trọng
            if len(data) > 1:
                remaining_length = data[1]
                print(f"Độ dài còn lại: {remaining_length} bytes")
                if packet_type_name == "SUBSCRIBE" and len(data) > 3:
                    packet_id = int.from_bytes(data[2:4], 'big')
                    print(f"  -> Packet ID: {packet_id}")
                elif packet_type_name == "CONNACK" and len(data) > 3:
                    return_code = data[3]
                    print(f"  -> Return Code: {return_code} (0 = Thành công, 5 = Not Authorized)")

            print("-" * 55 + "\n")
        except Exception as e:
            print(f"\n[PHÂN TÍCH LỖI] {e}\n")

# ========================================================================
# LỚP ĐĂNG NHẬP (KHÔNG ĐỔI)
# ========================================================================
class FacebookCustomLogin:
    def __init__(self, cookie):
        if not cookie: raise ValueError("Cookie không được để trống!")
        self.cookie = cookie
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        self.session = curl_requests.Session(impersonate="chrome120")
        self.session.headers.update({ 'accept-language': 'vi-VN,vi;q=0.9', 'user-agent': self.user_agent, 'Cookie': self.cookie })
        self.tokens: Dict[str, str] = {}
    def _find_token(self, text, patterns):
        for pattern in patterns:
            match = re.search(pattern, text)
            if match: return match.group(1)
        return None
    def login_and_get_tokens(self) -> Optional[Dict[str, str]]:
        print("🔄 [GIAI ĐOẠN 1] Bắt đầu xác thực bằng cookie...")
        try:
            response = self.session.get("https://www.facebook.com/me", timeout=30)
            response.raise_for_status()
            html_content = response.text
            if 'login' in str(response.url).lower(): raise Exception("Cookie không hợp lệ hoặc đã hết hạn.")
            print("   - Cookie hợp lệ.")
            c_user_match = re.search(r'c_user=(\d+)', self.cookie)
            if not c_user_match: raise Exception("Không tìm thấy c_user trong cookie.")
            self.tokens['user_id'] = c_user_match.group(1)
            dtsg_patterns = [r'name="fb_dtsg" value="([^"]+)"', r'"DTSGInitialData",\[\],{"token":"([^"]+)"', r'"token":"([^"]+)"']
            revision_patterns = [r'"client_revision":(\d+)', r'"revision":(\d+)']
            self.tokens['fb_dtsg'] = self._find_token(html_content, dtsg_patterns)
            self.tokens['revision'] = self._find_token(html_content, revision_patterns)
            missing_tokens = [token for token in ['user_id', 'fb_dtsg', 'revision'] if not self.tokens.get(token)]
            if missing_tokens: raise Exception(f"Không thể lấy đủ mã bảo mật. Thiếu: {', '.join(missing_tokens)}.")
            print(f"✅ Xác thực thành công! User ID: {self.tokens['user_id']}")
            return self.tokens
        except Exception as e:
            print(f"❌ Lỗi nghiêm trọng khi xác thực: {e}")
            return None
        finally:
            self.session.close()

# ========================================================================
# LỚP CLIENT CHÍNH (LOGIC MỚI)
# ========================================================================
class FacebookWebsocketClient:
    def __init__(self, cookie: str):
        self.cookie: str = cookie
        self.user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        self.tokens: Optional[Dict[str, str]] = {}
        self.websocket: Optional[ClientConnection] = None
        self.is_connected: bool = False
        self.analyzer = MqttPacketAnalyzer()

    async def _authenticate(self) -> bool:
        login_instance = FacebookCustomLogin(self.cookie)
        try:
            self.tokens = await asyncio.to_thread(login_instance.login_and_get_tokens)
            return bool(self.tokens)
        except Exception as e:
            print(f"Lỗi khi chạy tác vụ đăng nhập: {e}")
            return False

    async def _connect_websocket(self) -> bool:
        print("\n🔄 [GIAI ĐOẠN 2] Chuẩn bị kết nối WebSocket...")
        websocket_url = "wss://web-chat-e2ee.facebook.com/ws/chat"
        http_headers = { "Cookie": self.cookie, "User-Agent": self.user_agent, "Origin": "https://www.facebook.com" }
        try:
            print(f"   - Đang kết nối tới {websocket_url}...")
            self.websocket = await websockets.connect(websocket_url, additional_headers=http_headers, ping_interval=None, ping_timeout=None)
            self.is_connected = True
            print("\n=============================================="); print("✅ ĐÃ KẾT NỐI SOCKET THÀNH CÔNG!"); print("==============================================\n")
            return True
        except Exception as e:
            print(f"❌ Lỗi kết nối WebSocket không xác định: {e}")
            return False

    async def send_packet(self, payload: bytes, source: str):
        if not self.websocket or not self.is_connected: return
        try:
            self.analyzer.analyze(payload, f"CLIENT GỬI ĐI - {source}")
            await self.websocket.send(payload)
        except Exception as e:
            print(f"Lỗi khi gửi gói tin {source}: {e}")
            self.is_connected = False

    def _build_connect_packet(self) -> bytes:
        """Xây dựng gói tin CONNECT thật sự."""
        variable_header = b'\x00\x06MQIsdp\x03\xc2\x00\x14'
        user_id = self.tokens['user_id']
        session_id = random.randint(0, 2**31-1)
        payload_dict = {
            "u": user_id, "s": session_id, "cp": 3, "ecp": 10, "chat_on": True,
            "fg": False, "d": "{}", "ct": "fb", "mqtt_sid": "",
            "aid": "2220391788200892", "st": [], "pm": [], "dc": "", "df": "",
            "ds": "", "client_stack": 2, "a": self.user_agent
        }
        payload_str = json.dumps(payload_dict, separators=(",", ":"))
        payload_bytes = payload_str.encode('utf-8')
        payload = struct.pack('!H', len(payload_bytes)) + payload_bytes
        remaining_length = len(variable_header) + len(payload)
        remaining_length_bytes = self._encode_remaining_length(remaining_length)
        return b'\x10' + remaining_length_bytes + variable_header + payload

    def _encode_remaining_length(self, length: int) -> bytes:
        encoded = bytearray()
        while True:
            byte = length % 128
            length //= 128
            if length > 0: byte |= 128
            encoded.append(byte)
            if length == 0: break
        return bytes(encoded)

    async def _keepalive(self):
        """Tác vụ chạy nền để giữ kết nối."""
        await asyncio.sleep(5)
        while self.is_connected:
            try:
                await self.send_packet(b'\xc0\x00', "PINGREQ")
                await asyncio.sleep(20)
            except ConnectionClosed:
                print("...Kết nối đã đóng, dừng keepalive.")
                break
            except Exception as e:
                print(f"Lỗi trong tác vụ keepalive: {e}")
                self.is_connected = False
                break

    async def main_loop(self):
        """Vòng lặp chính để xử lý toàn bộ logic sau khi kết nối."""
        if not self.is_connected or not self.websocket: return

        print("🎧 Client đang ở trạng thái chờ gói tin đầu tiên từ server...")
        try:
            # === Bước 1: Chờ gói tin đầu tiên (SUBSCRIBE) ===
            first_message = await self.websocket.recv()
            self.analyzer.analyze(first_message, "SERVER GỬI VỀ (Gói đầu tiên)")
            
            packet_type_code = (first_message[0] & 0b11110000) >> 4
            if packet_type_code != 8: # Mã 8 là SUBSCRIBE
                print("❌ Kịch bản sai! Gói tin đầu tiên không phải SUBSCRIBE. Đang đóng kết nối.")
                return

            print("✅ Kịch bản đúng! Server đã gửi yêu cầu SUBSCRIBE.")
            packet_id_bytes = first_message[2:4]
            
            # === Bước 2: Gửi SUBACK trả lời ===
            suback_payload = b'\x90\x03' + packet_id_bytes + b'\x00'
            await self.send_packet(suback_payload, "SUBACK")
            
            # === Bước 3: Gửi CONNECT thật sự ===
            print("🚀 Đã trả lời SUBACK. Chuẩn bị gửi CONNECT thật...")
            real_connect_packet = self._build_connect_packet()
            await self.send_packet(real_connect_packet, "CONNECT (thật)")
            
            # === Bước 4: Bắt đầu tác vụ keepalive và tiếp tục lắng nghe ===
            print("📡 Bắt đầu tác vụ nền (keepalive) và tiếp tục lắng nghe các phản hồi...")
            keepalive_task = asyncio.create_task(self._keepalive())

            # Vòng lặp để lắng nghe các tin nhắn tiếp theo (CONNACK, PUBLISH, PINGRESP...)
            async for message in self.websocket:
                self.analyzer.analyze(message, "SERVER GỬI VỀ (Gói tiếp theo)")
            
            # Nếu vòng lặp kết thúc, hủy tác vụ keepalive
            keepalive_task.cancel()

        except ConnectionClosed as e:
            print(f"\n🔌 Kết nối WebSocket đã bị đóng: {e.reason} (code: {e.code})")
        finally:
            self.is_connected = False

    async def run(self):
        """Hàm chính điều phối toàn bộ quy trình."""
        if await self._authenticate():
            if await self._connect_websocket():
                await self.main_loop() # Chạy vòng lặp chính
        print("\nChương trình đã dừng.")

async def main():
    USER_COOKIE = "c_user=100069645502749; datr=nVuUaCoaTujheSXSkVQTR5Bl; dpr=1.25; fr=19zMTm3nHYuIHBwUE.AWfJwti6Krkz-CzSvXZd0cSKcdPf2nLa6GxDLKw4KGLyFHFfBDw.BolW1M..AAA.0.0.BolW1M.AWc-zgpelcKpohbJUsHmymp00Ww; locale=en_US; presence=C%7B%22lm3%22%3A%22sc.7902227066530894%22%2C%22t3%22%3A%5B%5D%2C%22utc3%22%3A1754617392518%2C%22v%22%3A1%7D; ps_l=1; ps_n=1; sb=W_J6aF-cqbqjMvg9UF83sbB7; wd=984x945; xs=38%3ASCKvGuMqkl3A8w%3A2%3A1754555224%3A-1%3A-1%3A%3AAcVYma8CdsZpmpYxkoMM44yQj17oYt2S9Rr1ORYO_Q" 
    if not USER_COOKIE:
        print("❌ Lỗi: Biến USER_COOKIE đang trống.")
        sys.exit(1)
    client = FacebookWebsocketClient(cookie=USER_COOKIE)
    await client.run()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, asyncio.CancelledError):
        print("\n👋 Chương trình đã được người dùng dừng lại. Tạm biệt!")