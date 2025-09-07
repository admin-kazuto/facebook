from datetime import datetime
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import Qt, QThread, pyqtSignal
import sys, hashlib, random, requests, time, unicodedata, urllib3, os
from PyQt5.QtWidgets import QVBoxLayout, QHBoxLayout, QMessageBox, QTextEdit, QComboBox
from PyQt5.QtWidgets import QFileDialog, QGroupBox, QFormLayout, QHeaderView
from PyQt5.QtWidgets import QTableWidget, QTableWidgetItem, QSpinBox, QCheckBox
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QLineEdit, QPushButton
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# <<< THAY ĐỔI / CẬP NHẬT >>>
# DANH SÁCH USER-AGENT MỚI (CẬP NHẬT 2023-2024)
USER_AGENTS = [
    # Samsung S22 Ultra (Android 13) - Facebook v408
    "[FBAN/FB4A;FBAV/408.0.0.24.109;FBBV/461875382;FBDM/{density=3.0,width=1080,height=2340};FBLC/vi_VN;FBRV/0;FBCR/VinaPhone;FBMF/samsung;FBBD/samsung;FBPN/com.facebook.katana;FBDV/SM-S901E;FBSV/13;FBOP/1;FBCA/arm64-v8a:;]",
    # Google Pixel 7 Pro (Android 13) - Facebook v412
    "[FBAN/FB4A;FBAV/412.0.0.22.115;FBBV/471832961;FBDM/{density=2.75,width=1080,height=2400};FBLC/vi_VN;FBRV/0;FBCR/MobiFone;FBMF/Google;FBBD/Google;FBPN/com.facebook.katana;FBDV/Pixel 7 Pro;FBSV/13;FBOP/1;FBCA/arm64-v8a:;]",
    # iPhone 14 Pro Max (iOS 16.3) - Facebook v405
    "[FBAN/FBIOS;FBDV/iPhone15,3;FBMD/iPhone;FBSN/iOS;FBSV/16.3;FBCR/Viettel;FBLC/vi_VN;FBBD/iPhone;FBMF/Apple;FBPN/com.facebook.facebook;FBDM/{density=3.0,width=1290,height=2796};FBAV/405.0.0.23.116;FBBV/456983742;]",
    # Xiaomi 12T (Android 12) - Facebook v403
    "[FBAN/FB4A;FBAV/403.0.0.24.106;FBBV/451336683;FBDM/{density=2.75,width=1080,height=2400};FBLC/vi_VN;FBRV/0;FBCR/Vietnamobile;FBMF/Xiaomi;FBBD/Xiaomi;FBPN/com.facebook.katana;FBDV/22071212AG;FBSV/12;FBOP/1;FBCA/arm64-v8a:;]",
    # Oppo Reno8 (Android 12) - Facebook v410
    "[FBAN/FB4A;FBAV/410.0.0.26.115;FBBV/466827339;FBDM/{density=2.75,width=1080,height=2400};FBLC/vi_VN;FBRV/0;FBCR/Viettel;FBMF/OPPO;FBBD/OPPO;FBPN/com.facebook.katana;FBDV/CPH2359;FBSV/12;FBOP/1;FBCA/arm64-v8a:;]",
    # Samsung Galaxy J7 (Android 6.0.1) - Dùng để giả lập thiết bị cũ hơn
    "[FBAN/FB4A;FBAV/153.0.0.53.88;FBBV/85253549;FBDM/{density=2.0,width=720,height=1280};FBLC/vi_VN;FBCR/VIETTEL;FBMF/samsung;FBBD/samsung;FBPN/com.facebook.katana;FBDV/SM-J700H;FBSV/6.0.1;FBOP/1;FBCA/armeabi-v7a:armeabi;]",
]


class FacebookRegister:
    def __init__(self, password, user_agent, proxy=None, output_file=None):
        self.password = password
        self.proxy = proxy
        self.output_file = output_file
        # <<< THAY ĐỔI / CẬP NHẬT >>> - Sử dụng API Key và App ID mới đã tìm thấy.
        self.data = {
            'api_key': '882a8490361da98702bf97a021ddc14d',
            'app_id': '350685531728', # Thêm app_id có thể giúp tăng độ tin cậy
            'attempt_login': True,
            'client_country_code': 'VN',
            'fb_api_caller_class': 'com.facebook.registration.protocol.RegisterAccountMethod',
            'fb_api_req_friendly_name': 'registerAccount',
            'format': 'json',
            'locale': 'vi_VN',
            'method': 'user.register',
            'password': self.password,
            'return_multiple_errors': True
        }
        self.headers = {'User-Agent': user_agent}
        self.ten_day_du = ''
        self.mail = ''
        self.userid = None
        self.access_token = None

    def RandomBirhDay(self):
        self.ngaysinh=datetime.strftime(datetime.fromtimestamp(random.randint(int(time.mktime(datetime.strptime('1985-01-01', '%Y-%m-%d').timetuple())), int(time.mktime(datetime.strptime('2000-12-30', '%Y-%m-%d').timetuple())))), '%Y-%m-%d')
        self.data.update({'birthday': self.ngaysinh})

    def RandomName(self):
        list_ten={'first': ['Nguyễn', 'Trần', 'Lê', 'Phạm', 'Hoàng', 'Huỳnh', 'Phan', 'Vũ', 'Võ', 'Đặng', 'Bùi', 'Đỗ', 'Hồ', 'Ngô', 'Dương'], 'mid': ['Văn', 'Thị', 'Minh', 'Thanh', 'Quốc', 'Tuấn', 'Đức', 'Hồng', 'Hải', 'Xuân', 'Kim', 'Bảo', 'Gia', 'Nhật', 'Thái'], 'last': ['Anh', 'An', 'Bảo', 'Bình', 'Dũng', 'Huy', 'Khánh', 'Linh', 'Long', 'Ngọc', 'Phúc', 'Quang', 'Sơn', 'Tùng', 'Vinh']}
        ho=random.choice(list_ten['first'])
        dem=random.choice(list_ten['mid'])
        ten=random.choice(list_ten['last'])
        self.ten_day_du=f'{ho} {dem} {ten}'
        usermail=''.join(c for c in unicodedata.normalize('NFD', self.ten_day_du).replace(' ', '').lower() if not unicodedata.combining(c))
        self.data.update({'firstname': ho})
        self.data.update({'lastname': f'{dem} {ten}'})
        self.usermail=usermail

    def RandomMail(self):
        self.mail=f'{self.usermail}{random.randint(1000, 9999)}@{random.choice(["hotmail.com", "outlook.com", "yahoo.com"])}'
        self.data.update({'email': self.mail})

    def RandomHash(self):
        hash_val=f'{hashlib.md5(str(time.time()).encode()).hexdigest()[0:8]}-{hashlib.md5(str(time.time()).encode()).hexdigest()[8:12]}-{hashlib.md5(str(time.time()).encode()).hexdigest()[12:16]}-{hashlib.md5(str(time.time()).encode()).hexdigest()[16:20]}-{hashlib.md5(str(time.time()).encode()).hexdigest()[20:32]}'
        self.data.update({'reg_instance': hash_val})

    def RandomGender(self):
        self.gender=random.choice(['M', 'F'])
        self.data.update({'gender': self.gender})

    def RandomSig(self):
        sig=''.join([f'{k}={v}' for k, v in sorted(self.data.items())])
        # <<< THAY ĐỔI / CẬP NHẬT >>> - Giữ nguyên Secret Key tương ứng với API cũ.
        ensig=hashlib.md5((sig + '62f8ce9f74b12f84c123cc23437a4a32').encode()).hexdigest()
        self.data['sig'] = ensig

    def SaveAccount(self):
        if not self.output_file: return
        with open(self.output_file, 'a', encoding='utf-8') as f:
            f.write(f'Live|{self.userid}|{self.password}|{self.mail}|{self.access_token}\n')

    def check_checkpoint(self):
        if not self.access_token:
            return (True, "Không có access token để kiểm tra")
        url = f"https://graph.facebook.com/v15.0/me?fields=id,name&access_token={self.access_token}"
        try:
            response = requests.get(url, headers={'User-Agent': self.headers['User-Agent']}, proxies=self.proxy, timeout=20, verify=False)
            data = response.json()
            if 'error' in data:
                error_msg = data['error'].get('message', 'Lỗi không xác định')
                return (True, f"Checkpoint: {error_msg}")
            elif 'id' in data and data['id'] == self.userid:
                return (False, "Tài khoản Live")
            else:
                return (True, f"Không xác định được trạng thái: {data}")
        except requests.exceptions.RequestException as e:
            return (True, f"Lỗi mạng khi kiểm tra checkpoint: {e}")

    def Register(self):
        try:
            reg = requests.post('https://b-api.facebook.com/method/user.register', data=self.data, headers=self.headers, verify=False, proxies=self.proxy, timeout=30).json()
        except requests.exceptions.RequestException as e:
            return {'success': False, 'message': f'Lỗi Kết Nối: {e}'}
        except Exception as e:
            return {'success': False, 'message': f'Lỗi Không Xác Định: {e}'}

        self.userid = reg.get('session_info', {}).get('uid')
        self.access_token = reg.get('session_info', {}).get('access_token')
        
        if self.userid and self.access_token:
            is_checkpointed, status_message = self.check_checkpoint()
            if not is_checkpointed:
                self.SaveAccount()
                return {'success': True, 'message': status_message, 'data': {'Tên Facebook': self.ten_day_du, 'ID Facebook': self.userid, 'Email': self.mail, 'Access_Token': self.access_token, 'Proxies': self.proxy}}
            else:
                return {'success': False, 'message': status_message}
        else:
            error_msg = reg.get('error_msg', 'Lỗi Không Xác Định Từ Facebook')
            return {'success': False, 'message': f'Reg Thất Bại: {error_msg}'}

# <<< THAY ĐỔI / CẬP NHẬT >>> - Hàm được viết lại để hỗ trợ định dạng host:port:user:pass
# <<< THAY THẾ TOÀN BỘ HÀM CŨ BẰNG HÀM NÀY >>>
def ConvertProxy(proxy: str):
    """
    Chuyển đổi chuỗi proxy sang định dạng mà thư viện requests có thể sử dụng.
    Hỗ trợ các định dạng:
    - host:port (HTTP/HTTPS)
    - host:port:user:password (HTTP/HTTPS)
    - host:port (SOCKS5) -> Giả định là SOCKS5 nếu có cài PySocks
    - host:port:user:password (SOCKS5) -> Giả định là SOCKS5 nếu có cài PySocks
    """
    if not proxy:
        return None
    try:
        parts = proxy.strip().split(':')
        
        # Thử kiểm tra xem thư viện SOCKS đã được cài chưa
        try:
            import socks
            # Nếu cài rồi, ưu tiên dùng SOCKS5 vì nó tốt hơn
            proxy_scheme = "socks5h" # socks5h để phân giải DNS qua proxy, ẩn danh tốt hơn
        except ImportError:
            # Nếu chưa cài, quay về dùng HTTP
            proxy_scheme = "http"

        if len(parts) == 2:  # Định dạng host:port
            host, port = parts
            proxy_url = f'{proxy_scheme}://{host}:{port}'
            return {'http': proxy_url, 'https': proxy_url}
        elif len(parts) == 4:  # Định dạng host:port:user:password
            host, port, user, password = parts
            proxy_url = f'{proxy_scheme}://{user}:{password}@{host}:{port}'
            return {'http': proxy_url, 'https': proxy_url}
        else:
            print(f"Cảnh báo: Định dạng proxy không hợp lệ, bỏ qua: '{proxy}'")
            return None
    except Exception as e:
        print(f"Lỗi chuyển đổi proxy '{proxy}': {e}")
        return None

class WorkerThread(QThread):
    result_signal=pyqtSignal(dict)
    finished_signal=pyqtSignal()
    countdown_signal = pyqtSignal(int, int)
    
    # <<< THAY ĐỔI / CẬP NHẬT >>> - Nhận cả danh sách User Agent thay vì 1 cái cố định
    def __init__(self, password, num_accounts, delay, use_proxies, proxies_list, output_file, thread_id, user_agents_list):
        super().__init__()
        self.password=password
        self.num_accounts=num_accounts
        self.delay=delay
        self.use_proxies=use_proxies
        self.proxies_list=proxies_list
        self.output_file = output_file
        self.thread_id = thread_id
        self.user_agents_list = user_agents_list # Lưu cả danh sách
        self.is_running=True

    def run(self):
        for i in range(self.num_accounts):
            if not self.is_running: break
            
            self.countdown_signal.emit(self.thread_id, 0)

            proxy_to_use=None
            proxy_str='Không Dùng'
            if self.use_proxies and self.proxies_list:
                proxy_str=random.choice(self.proxies_list)
                proxy_to_use=ConvertProxy(proxy_str)
            
            # <<< THAY ĐỔI / CẬP NHẬT >>> - Chọn ngẫu nhiên UA mới cho mỗi lần đăng ký
            user_agent_for_this_run = random.choice(self.user_agents_list)
            
            api=FacebookRegister(password=self.password, user_agent=user_agent_for_this_run, proxy=proxy_to_use, output_file=self.output_file)

            api.RandomBirhDay()
            api.RandomName()
            api.RandomMail()
            api.RandomHash()
            api.RandomGender()
            api.RandomSig()
            
            result=api.Register()
            result['stt'] = f"Luồng {self.thread_id}"
            result['proxy_used']=proxy_str
            self.result_signal.emit(result)
            
            if self.is_running and i < self.num_accounts - 1 and self.delay > 0:
                for remaining in range(self.delay, 0, -1):
                    if not self.is_running: break
                    self.countdown_signal.emit(self.thread_id, remaining)
                    time.sleep(1)
                
        self.finished_signal.emit()

    def stop(self): self.is_running=False


class App(QWidget):
    def __init__(self):
        super().__init__()
        self.proxies_list=[]
        self.delay_list = []
        self.worker_threads = []
        self.finished_thread_count = 0
        self.thread_statuses = {}
        self.config_layout = None 
        
        self.init_ui()
        self.load_theme('theme.qss')

    def init_ui(self):
        self.setWindowTitle('Kuro Tool - Facebook Register Pro')
        self.setGeometry(100, 100, 1000, 700)
        main_layout=QVBoxLayout()
        config_groupbox=QGroupBox('Cấu Hình')
        self.config_layout=QFormLayout()
        
        self.password_input=QLineEdit()
        self.password_input.setPlaceholderText('Nhập Mật Khẩu')
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_button=QPushButton('Hiện Mật Khẩu')
        self.password_button.setCheckable(True)
        self.password_button.clicked.connect(self.toggle_password_visibility)
        password_layout=QHBoxLayout()
        password_layout.addWidget(self.password_input)
        password_layout.addWidget(self.password_button)
        self.config_layout.addRow('Mật Khẩu:', password_layout)
        
        self.quantity_spinbox=QSpinBox()
        self.quantity_spinbox.setMinimum(1)
        self.quantity_spinbox.setMaximum(10000)
        self.config_layout.addRow('Tổng Số Lượng:', self.quantity_spinbox)
        
        self.thread_spinbox = QSpinBox()
        self.thread_spinbox.setMinimum(1)
        self.thread_spinbox.setMaximum(50)
        self.thread_spinbox.setValue(1)
        self.config_layout.addRow('Số Luồng:', self.thread_spinbox)

        self.delay_mode_combo = QComboBox()
        self.delay_mode_combo.addItems(["Chung (Toàn bộ)", "Ngẫu nhiên (Random)", "Theo File"])
        self.delay_mode_combo.currentIndexChanged.connect(self.toggle_delay_widgets)
        self.config_layout.addRow('Chế Độ Delay:', self.delay_mode_combo)

        self.delay_spinbox=QSpinBox()
        self.delay_spinbox.setMinimum(0)
        self.delay_spinbox.setMaximum(3600)
        self.delay_global_layout = QHBoxLayout()
        self.delay_global_layout.addWidget(self.delay_spinbox)
        self.config_layout.addRow('Delay Chung (Giây):', self.delay_global_layout)
        
        self.delay_min_spinbox = QSpinBox()
        self.delay_min_spinbox.setRange(0, 3600)
        self.delay_max_spinbox = QSpinBox()
        self.delay_max_spinbox.setRange(0, 3600)
        self.delay_random_layout = QHBoxLayout()
        self.delay_random_layout.addWidget(QLabel("Từ:"))
        self.delay_random_layout.addWidget(self.delay_min_spinbox)
        self.delay_random_layout.addWidget(QLabel("đến:"))
        self.delay_random_layout.addWidget(self.delay_max_spinbox)
        self.delay_random_layout.addWidget(QLabel("giây"))
        self.delay_random_row_label = QLabel("Delay Ngẫu nhiên:")
        self.config_layout.addRow(self.delay_random_row_label, self.delay_random_layout)

        self.delay_file_path_input = QLineEdit()
        self.delay_file_path_input.setPlaceholderText("Đường dẫn file chứa delay (mỗi delay 1 dòng)")
        self.delay_file_path_input.setReadOnly(True)
        self.open_delay_file_button = QPushButton("Mở File Delay")
        self.open_delay_file_button.clicked.connect(self.open_delay_file)
        self.delay_file_layout = QHBoxLayout()
        self.delay_file_layout.addWidget(self.delay_file_path_input)
        self.delay_file_layout.addWidget(self.open_delay_file_button)
        self.delay_file_row_label = QLabel("File Delay:")
        self.config_layout.addRow(self.delay_file_row_label, self.delay_file_layout)
        
        self.toggle_delay_widgets()
        
        self.use_proxies_checkbox=QCheckBox('Sử Dụng Proxies')
        self.use_proxies_checkbox.stateChanged.connect(self.toggle_proxies_widgets)
        self.config_layout.addRow(self.use_proxies_checkbox)
        self.proxy_path_input=QLineEdit()
        self.proxy_path_input.setPlaceholderText('Đường Dẫn File Proxies (host:port hoặc host:port:user:pass)')
        self.proxy_path_input.setReadOnly(True)
        self.open_proxy_file_button=QPushButton('Mở File')
        self.open_proxy_file_button.clicked.connect(self.open_proxy_file)
        proxy_file_layout=QHBoxLayout()
        proxy_file_layout.addWidget(self.proxy_path_input)
        proxy_file_layout.addWidget(self.open_proxy_file_button)
        self.config_layout.addRow(proxy_file_layout)
        self.toggle_proxies_widgets()

        config_groupbox.setLayout(self.config_layout)
        main_layout.addWidget(config_groupbox)
        
        self.status_label = QLabel("Sẵn sàng...")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("color: #5294e2; font-weight: bold; font-size: 15px;")
        main_layout.addWidget(self.status_label)
        
        control_layout=QHBoxLayout()
        self.start_button=QPushButton('Bắt Đầu')
        self.start_button.clicked.connect(self.start_registration)
        self.stop_button=QPushButton('Kết Thúc')
        self.stop_button.clicked.connect(self.stop_registration)
        self.stop_button.setEnabled(False)
        control_layout.addWidget(self.start_button)
        control_layout.addWidget(self.stop_button)
        main_layout.addLayout(control_layout)
        
        self.result_table=QTableWidget()
        self.result_table.setColumnCount(7)
        self.result_table.setHorizontalHeaderLabels(['Luồng', 'Proxies', 'Tên Facebook', 'ID Facebook', 'Email', 'Access_Token', 'Trạng Thái'])
        self.result_table.verticalHeader().setVisible(False)
        header=self.result_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        for i in range(1, self.result_table.columnCount()): header.setSectionResizeMode(i, QHeaderView.Stretch)
        main_layout.addWidget(self.result_table)

        self.setLayout(main_layout)

    def start_registration(self):
        password=self.password_input.text()
        if not password:
            QMessageBox.warning(self, 'Lỗi', 'Vui Lòng Nhập Mật Khẩu'); return
        if self.use_proxies_checkbox.isChecked() and not self.proxies_list:
            QMessageBox.warning(self, 'Lỗi', 'Vui Lòng Chọn File Proxies Hoặc Bỏ Chọn "Sử Dụng Proxies"'); return
        
        delay_mode = self.delay_mode_combo.currentIndex()
        if delay_mode == 1:
            if self.delay_min_spinbox.value() > self.delay_max_spinbox.value():
                QMessageBox.warning(self, 'Lỗi Cấu Hình', 'Delay tối thiểu không được lớn hơn delay tối đa.'); return
        elif delay_mode == 2:
            if not self.delay_list:
                QMessageBox.warning(self, 'Lỗi Cấu Hình', 'Bạn đã chọn chế độ delay theo file nhưng chưa tải file hoặc file rỗng/không hợp lệ.'); return

        self.result_table.setRowCount(0)
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        
        total_accounts = self.quantity_spinbox.value()
        num_threads = self.thread_spinbox.value()

        self.worker_threads.clear()
        self.finished_thread_count = 0
        self.thread_statuses.clear()
        for i in range(1, num_threads + 1):
            self.thread_statuses[i] = "Khởi động..."
        self.build_and_set_status_label()

        base_accounts_per_thread = total_accounts // num_threads
        extra_accounts = total_accounts % num_threads

        for i in range(num_threads):
            accounts_for_this_thread = base_accounts_per_thread
            if i < extra_accounts:
                accounts_for_this_thread += 1
            if accounts_for_this_thread == 0:
                continue
            
            delay_for_this_thread = 0
            if delay_mode == 0:
                delay_for_this_thread = self.delay_spinbox.value()
            elif delay_mode == 1:
                delay_for_this_thread = random.randint(self.delay_min_spinbox.value(), self.delay_max_spinbox.value())
            elif delay_mode == 2:
                delay_for_this_thread = self.delay_list[i % len(self.delay_list)]

            output_file = f'luong_{i+1}_live.txt'
            # <<< THAY ĐỔI / CẬP NHẬT >>> - Truyền cả danh sách User Agent vào luồng
            thread = WorkerThread(
                password=password, num_accounts=accounts_for_this_thread, delay=delay_for_this_thread, 
                use_proxies=self.use_proxies_checkbox.isChecked(), proxies_list=self.proxies_list,
                output_file=output_file, thread_id=i + 1, 
                user_agents_list=USER_AGENTS
            )
            
            thread.result_signal.connect(self.update_result_table)
            thread.finished_signal.connect(self.on_a_thread_finished)
            thread.countdown_signal.connect(self.update_thread_status)
            
            self.worker_threads.append(thread)
            thread.start()

    def update_result_table(self, result):
        row_count=self.result_table.rowCount()
        self.result_table.insertRow(row_count)
        
        stt_item=QTableWidgetItem(str(result.get('stt', '')))
        proxy_item = QTableWidgetItem(result.get('proxy_used', ''))
        
        if result['success']:
            data=result['data']
            status_item=QTableWidgetItem(result.get('message', 'Live'))
            ten_item=QTableWidgetItem(data.get('Tên Facebook', ''))
            user_id_item=QTableWidgetItem(str(data.get('ID Facebook', '')))
            email_item=QTableWidgetItem(data.get('Email', ''))
            access_token_item=QTableWidgetItem(data.get('Access_Token', ''))
        else:
            status_item=QTableWidgetItem(result.get('message', 'Thất Bại'))
            ten_item=QTableWidgetItem('N/A')
            user_id_item=QTableWidgetItem('N/A')
            email_item=QTableWidgetItem('N/A')
            access_token_item=QTableWidgetItem('N/A')
        
        for item in [stt_item, proxy_item, status_item, ten_item, user_id_item, email_item, access_token_item]:
            item.setTextAlignment(Qt.AlignCenter)
        
        self.result_table.setItem(row_count, 0, stt_item)
        self.result_table.setItem(row_count, 1, proxy_item)
        self.result_table.setItem(row_count, 2, ten_item)
        self.result_table.setItem(row_count, 3, user_id_item)
        self.result_table.setItem(row_count, 4, email_item)
        self.result_table.setItem(row_count, 5, access_token_item)
        self.result_table.setItem(row_count, 6, status_item)

    def toggle_delay_widgets(self):
        mode = self.delay_mode_combo.currentIndex()
        is_global = (mode == 0)
        self.config_layout.labelForField(self.delay_global_layout).setVisible(is_global)
        for i in range(self.delay_global_layout.count()): self.delay_global_layout.itemAt(i).widget().setVisible(is_global)
        is_random = (mode == 1)
        self.delay_random_row_label.setVisible(is_random)
        for i in range(self.delay_random_layout.count()): self.delay_random_layout.itemAt(i).widget().setVisible(is_random)
        is_file = (mode == 2)
        self.delay_file_row_label.setVisible(is_file)
        for i in range(self.delay_file_layout.count()): self.delay_file_layout.itemAt(i).widget().setVisible(is_file)

    def open_delay_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, 'Chọn File Chứa Delay', '', 'Text Files (*.txt);;All Files (*)')
        if file_path:
            self.delay_file_path_input.setText(file_path)
            temp_list = []
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        stripped_line = line.strip()
                        if stripped_line:
                            try: temp_list.append(int(stripped_line))
                            except ValueError: print(f"Cảnh báo: Bỏ qua dòng không hợp lệ trong file delay: '{stripped_line}'")
                self.delay_list = temp_list
                QMessageBox.information(self, 'Thông Báo', f'Đã tải thành công {len(self.delay_list)} giá trị delay.')
            except Exception as e:
                QMessageBox.critical(self, 'Lỗi', f'Không thể đọc file delay: {e}')
                self.delay_list = []
    
    def load_theme(self, filename):
        try:
            with open(filename, 'r', encoding='utf-8') as f: self.setStyleSheet(f.read())
        except FileNotFoundError:
            print(f"Không tìm thấy file theme: {filename}")
            self.status_label.setStyleSheet("color: blue; font-weight: bold; font-size: 15px;")

    def toggle_password_visibility(self):
        if self.password_input.echoMode()==QLineEdit.Password:
            self.password_input.setEchoMode(QLineEdit.Normal)
            self.password_button.setText('Ẩn Mật Khẩu')
        else:
            self.password_input.setEchoMode(QLineEdit.Password)
            self.password_button.setText('Hiện Mật Khẩu')

    def toggle_proxies_widgets(self):
        is_checked=self.use_proxies_checkbox.isChecked()
        self.proxy_path_input.setVisible(is_checked)
        self.open_proxy_file_button.setVisible(is_checked)

    def open_proxy_file(self):
        file_path, _=QFileDialog.getOpenFileName(self, 'Chọn File Proxies', '', 'Text Files (*.txt);;All Files (*)')
        if file_path:
            self.proxy_path_input.setText(file_path)
            try:
                with open(file_path, 'r', encoding='utf-8') as f: self.proxies_list=[line.strip() for line in f if line.strip()]
                QMessageBox.information(self, 'Thông Báo', f'Đã Tải Thành Công {len(self.proxies_list)} Proxies')
            except:
                QMessageBox.critical(self, 'Lỗi', f'Không Thể Lấy Proxies!!')
                self.proxies_list=[]

    def stop_registration(self):
        for thread in self.worker_threads:
            if thread.isRunning():
                thread.stop()
                thread.wait()
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.status_label.setText("Đã dừng!")
        self.thread_statuses.clear()

    def update_thread_status(self, thread_id, remaining_time):
        if thread_id in self.thread_statuses:
            if remaining_time > 0: self.thread_statuses[thread_id] = f"Chờ {remaining_time}s"
            else: self.thread_statuses[thread_id] = "Đang chạy..."
            self.build_and_set_status_label()
    
    def build_and_set_status_label(self):
        sorted_statuses = sorted(self.thread_statuses.items())
        status_parts = [f"Luồng {thread_id}: {status}" for thread_id, status in sorted_statuses]
        self.status_label.setText(" | ".join(status_parts))

    def on_a_thread_finished(self):
        finished_thread = self.sender()
        if finished_thread and finished_thread.thread_id in self.thread_statuses:
            self.thread_statuses[finished_thread.thread_id] = "Hoàn thành"
            self.build_and_set_status_label()

        self.finished_thread_count += 1
        if self.finished_thread_count >= len(self.worker_threads):
            self.start_button.setEnabled(True)
            self.stop_button.setEnabled(False)
            self.status_label.setText("Tất cả đã hoàn tất!")
            QMessageBox.information(self, "Hoàn Tất", "Tất cả các luồng đã hoàn thành công việc!")


if __name__=='__main__':
    app = QApplication(sys.argv)
    window = App()
    window.show()
    sys.exit(app.exec_())