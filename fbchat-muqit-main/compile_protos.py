# --- File: compile_protos.py ---
# Một script Python chuyên dụng để tìm và biên dịch tất cả các file .proto

import os
import subprocess
import sys

def compile_all_protos():
    """
    Tìm và biên dịch tất cả các file .proto trong thư mục 'messaging_schemas'.
    """
    project_root = os.path.dirname(os.path.abspath(__file__))
    proto_source_dir = os.path.join(project_root, 'messaging_schemas')
    output_dir = project_root

    if not os.path.isdir(proto_source_dir):
        print(f"Lỗi: Không tìm thấy thư mục '{proto_source_dir}'")
        return

    proto_files = []
    for root, _, files in os.walk(proto_source_dir):
        for file in files:
            if file.endswith('.proto'):
                proto_files.append(os.path.join(root, file))

    if not proto_files:
        print("Không tìm thấy file .proto nào để biên dịch.")
        return

    print(f"Đã tìm thấy {len(proto_files)} file .proto. Bắt đầu biên dịch...")
    print(f"Thư mục đầu ra: {output_dir}")

    # Lệnh cơ bản để gọi protoc
    # Chúng ta sẽ truyền đường dẫn đầy đủ cho mỗi tham số để đảm bảo tính chính xác
    command_template = [
        sys.executable,  # Sử dụng đúng Python của môi trường ảo
        '-m',
        'grpc_tools.protoc',
        f'--proto_path={proto_source_dir}',
        f'--python_out={output_dir}'
    ]

    success_count = 0
    fail_count = 0

    for file_path in proto_files:
        print(f"  -> Đang biên dịch: {os.path.relpath(file_path, project_root)}")
        try:
            # Thêm file cần biên dịch vào lệnh và thực thi
            subprocess.run(command_template + [file_path], check=True, capture_output=True, text=True)
            success_count += 1
        except subprocess.CalledProcessError as e:
            # In ra lỗi nếu có
            print(f"    ❌ LỖI KHI BIÊN DỊCH FILE: {os.path.basename(file_path)}")
            print(f"    Lỗi từ protoc:\n{e.stderr}")
            fail_count += 1
            
    print("-" * 30)
    if fail_count == 0:
        print(f"✅ HOÀN TẤT! Đã biên dịch thành công {success_count} file.")
    else:
        print(f"⚠️  Hoàn tất với {fail_count} lỗi. Vui lòng kiểm tra lại.")


if __name__ == "__main__":
    compile_all_protos()