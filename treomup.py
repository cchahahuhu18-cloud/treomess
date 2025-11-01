import multiprocessing
import requests
import os
import re
import json
import time
import random
import pyfiglet
from pystyle import Colors, Colorate, Center
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

console = Console()

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def create_main_banner():
    banner = pyfiglet.figlet_format('Tran Trong Tan', font="slant")
    # Tạo banner với gradient màu xanh cyan
    colored_banner = Colorate.Horizontal(Colors.cyan_to_blue, banner, 1)
    return colored_banner

def create_instructions():
    instructions = """🔹 HƯỚNG DẪN SỬ DỤNG TOOL TREO NGÔN 🔹
1️⃣ Nhập số lượng tài khoản Facebook muốn chạy.
2️⃣ Nhập Cookie cho từng tài khoản (hiển thị tên tài khoản sau khi nhập).
3️⃣ Tool tự động lấy danh sách box, chọn box bằng số thứ tự (VD: 1,3).
4️⃣ Nhập tên file .txt chứa ngôn.
5️⃣ Nhập thời gian delay (giây) giữa các lần gửi tin nhắn.
⚠️ Lưu ý: Đảm bảo file .txt và cookie hợp lệ!
"""
    # Tô màu vàng cho hướng dẫn
    colored_instructions = Colorate.Horizontal(Colors.yellow_to_green, instructions, 1)
    return colored_instructions

def check_live(cookie):
    try:
        if 'c_user=' not in cookie:
            return {"status": "failed", "msg": "Cookie không chứa user_id"}
        
        user_id = cookie.split('c_user=')[1].split(';')[0]
        headers = {
            'authority': 'm.facebook.com',
            'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
            'accept-language': 'vi-VN,vi;q=0.9',
            'cache-control': 'max-age=0',
            'cookie': cookie,
            'sec-ch-ua': '"Not_A Brand";v="99", "Google Chrome";v="109", "Chromium";v="109"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-ch-ua-platform-version': '"0.1.0"',
            'sec-fetch-dest': 'document',
            'sec-fetch-mode': 'navigate',
            'sec-fetch-site': 'same-origin',
            'sec-fetch-user': '?1',
            'upgrade-insecure-requests': '1',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36'
        }
        profile_response = requests.get(f'https://m.facebook.com/profile.php?id={user_id}', headers=headers, timeout=30)
        name = profile_response.text.split('<title>')[1].split('<')[0].strip()
        return {
            "status": "success",
            "name": name,
            "user_id": user_id,
            "msg": "successful"
        }
    except Exception as e:
        return {"status": "failed", "msg": f"Lỗi xảy ra: {str(e)}"}

def check_account_status(cookie, user_id):
    try:
        headers = {
            'authority': 'www.facebook.com',
            'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
            'accept-language': 'vi',
            'sec-ch-prefers-color-scheme': 'light',
            'sec-ch-ua': '"Chromium";v="106", "Google Chrome";v="106", "Not;A=Brand";v="99"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'document',
            'sec-fetch-mode': 'navigate',
            'sec-fetch-site': 'none',
            'sec-fetch-user': '?1',
            'upgrade-insecure-requests': '1',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/106.0.0.0 Safari/537.36',
            'Cookie': cookie
        }
        session = requests.Session()
        get = session.get('https://www.facebook.com/me', headers=headers).url
        url = 'https://www.facebook.com/' + get.split('%2F')[-2] + '/' if 'next=' in get else get
        response = session.get(url, headers=headers, params={"locale": "vi_VN"})
        data_split = response.text.split('"CurrentUserInitialData",[],{')
        json_data = '{' + data_split[1].split('},')[0] + '}'
        parsed_data = json.loads(json_data)
        id = parsed_data.get('USER_ID', '0')
        name = parsed_data.get('NAME', '')
        if id == '0' and name == '':
            return 'cookieout'
        elif '828281030927956' in response.text:
            return '956'
        elif '1501092823525282' in response.text:
            return '282'
        elif '601051028565049' in response.text:
            return 'spam'
        else:
            return {'success': 200, 'id': id, 'name': name}
    except:
        return 'error'

def load_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        if not content.strip():
            raise Exception(f"File {file_path} trống!")
        return content
    except Exception as e:
        raise Exception(f"Lỗi đọc file {file_path}: {str(e)}")

def parse_selection(input_str, max_index):
    try:
        numbers = [int(i.strip()) for i in input_str.split(',')]
        return [n for n in numbers if 1 <= n <= max_index]
    except:
        print(Colorate.Horizontal(Colors.red_to_white, "Định dạng không hợp lệ!", 1))
        return []

def display_threads_table(threads_list, account_name):
    """Hiển thị danh sách box với Rich Table"""
    table = Table(
        title=f"📦 DANH SÁCH BOX - TÀI KHOẢN: {account_name}",
        title_style="bold magenta",
        box=box.DOUBLE_EDGE,
        header_style="bold cyan",
        show_header=True,
        highlight=True
    )
    
    table.add_column("STT", style="bold yellow", width=8, justify="center")
    table.add_column("Tên Box", style="bold green", width=50)
    table.add_column("ID Box", style="bold blue", width=20)
    
    for idx, thread in enumerate(threads_list, 1):
        thread_name = thread.get('thread_name', 'Không có tên') or 'Không có tên'
        display_name = f"{thread_name[:45]}{'...' if len(thread_name) > 45 else ''}"
        table.add_row(
            str(idx),
            display_name,
            str(thread['thread_id'])
        )
    
    console.print(table)

class Messenger:
    def __init__(self, cookie):
        self.cookie = cookie
        self.user_id = self.get_user_id()
        self.fb_dtsg = None
        self.init_params()
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36"
        ]

    def get_user_id(self):
        try:
            return re.search(r"c_user=(\d+)", self.cookie).group(1)
        except:
            raise Exception("Cookie không hợp lệ")

    def init_params(self):
        headers = {
            'Cookie': self.cookie,
            'User-Agent': 'Mozilla/5.0'
        }
        try:
            for url in ['https://www.facebook.com', 'https://mbasic.facebook.com', 'https://m.facebook.com']:
                response = requests.get(url, headers=headers)
                match = re.search(r'name="fb_dtsg" value="(.*?)"', response.text)
                if match:
                    self.fb_dtsg = match.group(1)
                    return
            raise Exception("Không tìm thấy fb_dtsg")
        except Exception as e:
            raise Exception(f"Lỗi khởi tạo: {str(e)}")

    def send_message(self, recipient_id, message):
        timestamp = int(time.time() * 1000)
        data = {
            'fb_dtsg': self.fb_dtsg,
            '__user': self.user_id,
            'body': message,
            'action_type': 'ma-type:user-generated-message',
            'timestamp': timestamp,
            'offline_threading_id': str(timestamp),
            'message_id': str(timestamp),
            'thread_fbid': recipient_id,
            'source': 'source:chat:web',
            'client': 'mercury'
        }
        headers = {
            'Cookie': self.cookie,
            'User-Agent': 'Mozilla/5.0',
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        try:
            response = requests.post('https://www.facebook.com/messaging/send/', data=data, headers=headers)
            return response.status_code == 200
        except:
            return False

    def get_thread_list(self, limit=100):
        headers = {
            'Cookie': self.cookie,
            'User-Agent': random.choice(self.user_agents),
            'Content-Type': 'application/x-www-form-urlencoded',
            'Accept': '*/*',
            'Accept-Language': 'en-US,en;q=0.9,vi;q=0.8',
            'Origin': 'https://www.facebook.com',
            'Referer': 'https://www.facebook.com/',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
            'X-FB-Friendly-Name': 'MessengerThreadListQuery',
            'X-FB-LSD': 'null'
        }
        
        form_data = {
            "av": self.user_id,
            "__user": self.user_id,
            "__a": "1",
            "__req": "1b",
            "__hs": "19234.HYP:comet_pkg.2.1..2.1",
            "dpr": "1",
            "__ccg": "EXCELLENT",
            "__rev": "1015919737",
            "__comet_req": "15",
            "fb_dtsg": self.fb_dtsg,
            "jazoest": "null",
            "lsd": "null",
            "__spin_r": "",
            "__spin_b": "trunk",
            "__spin_t": str(int(time.time())),
            "queries": json.dumps({
                "o0": {
                    "doc_id": "3336396659757871",
                    "query_params": {
                        "limit": limit,
                        "before": None,
                        "tags": ["INBOX"],
                        "includeDeliveryReceipts": False,
                        "includeSeqID": True,
                    }
                }
            })
        }
        
        try:
            response = requests.post(
                'https://www.facebook.com/api/graphqlbatch/',
                data=form_data,
                headers=headers,
                timeout=15
            )
            
            if response.status_code != 200:
                return {"error": f"HTTP Error: {response.status_code}"}
            
            response_text = response.text.split('{"successful_results"')[0]
            data = json.loads(response_text)
            
            if "o0" not in data:
                return {"error": "Không tìm thấy dữ liệu thread list"}
            
            if "errors" in data["o0"]:
                return {"error": f"Facebook API Error: {data['o0']['errors'][0]['summary']}"}
            
            threads = data["o0"]["data"]["viewer"]["message_threads"]["nodes"]
            thread_list = []
            
            for thread in threads:
                if not thread.get("thread_key") or not thread["thread_key"].get("thread_fbid"):
                    continue
                thread_list.append({
                    "thread_id": thread["thread_key"]["thread_fbid"],
                    "thread_name": thread.get("name", "Không có tên")
                })
            
            return {
                "success": True,
                "thread_count": len(thread_list),
                "threads": thread_list
            }
            
        except json.JSONDecodeError as e:
            return {"error": f"Lỗi parse JSON: {str(e)}"}
        except Exception as e:
            return {"error": f"Lỗi không xác định: {str(e)}"}

def start_spam(cookie, account_name, user_id, thread_ids, thread_names, message_text, delay_range):
    try:
        messenger = Messenger(cookie)
        while True:
            status = check_account_status(cookie, user_id)
            if status == '956':
                print(Colorate.Horizontal(Colors.red_to_white, f"❌ Tài khoản {account_name} bị checkpoint 956!", 1))
                break
            elif status == '282':
                print(Colorate.Horizontal(Colors.red_to_white, f"❌ Tài khoản {account_name} bị checkpoint 282!", 1))
                break
            elif status == 'spam':
                print(Colorate.Horizontal(Colors.red_to_white, f"❌ Tài khoản {account_name} bị ăn spam tự động!", 1))
                break
            elif status == 'cookieout' or status == 'error':
                print(Colorate.Horizontal(Colors.red_to_white, f"❌ Tài khoản {account_name} cookie không hợp lệ hoặc lỗi!", 1))
                break

            for thread_id, thread_name in zip(thread_ids, thread_names):
                success = messenger.send_message(thread_id, message_text)
                if success:
                    status_text = Colorate.Horizontal(Colors.green_to_white, "Thành Công", 1)
                else:
                    status_text = Colorate.Horizontal(Colors.red_to_white, "Thất Bại", 1)
                
                # Sử dụng màu gradient có sẵn
                user_text = Colorate.Horizontal(Colors.cyan_to_blue, f"👤 User: {account_name}", 1)
                box_text = Colorate.Horizontal(Colors.yellow_to_green, f"📦 Box: {thread_name}", 1)
                status_label = Colorate.Horizontal(Colors.purple_to_red, "Status:", 1)
                
                print(f"{user_text} | {box_text} | {status_label} {status_text}")
                
                delay = random.randint(delay_range[0], delay_range[1])
                delay_text = Colorate.Horizontal(Colors.cyan_to_blue, f"⏰ Delay: {delay} giây", 1)
                print(delay_text)
                time.sleep(delay)
    except Exception as e:
        print(Colorate.Horizontal(Colors.red_to_white, f"❌ Lỗi tài khoản {account_name}: {str(e)}", 1))
        return

def start_multiple_accounts():
    clear()
    print(Center.XCenter(create_main_banner()))
    print("\n")
    print(Center.XCenter(create_instructions()))
    print("\n")
    
    try:
        num_accounts = int(input(Colorate.Horizontal(Colors.cyan_to_blue, "💠 Nhập số lượng tài khoản Facebook muốn chạy: ", 1)))
        if num_accounts < 1:
            print(Colorate.Horizontal(Colors.red_to_white, "❌ Số lượng tài khoản phải lớn hơn 0. Thoát chương trình.", 1))
            return
    except ValueError:
        print(Colorate.Horizontal(Colors.red_to_white, "❌ Số lượng tài khoản phải là số nguyên. Thoát chương trình.", 1))
        return

    # Nhập delay từ console
    try:
        min_delay = int(input(Colorate.Horizontal(Colors.yellow_to_green, "⏱️ Nhập thời gian delay tối thiểu (giây): ", 1)))
        max_delay = int(input(Colorate.Horizontal(Colors.yellow_to_green, "⏱️ Nhập thời gian delay tối đa (giây): ", 1)))
        
        if min_delay < 1 or max_delay < 1:
            print(Colorate.Horizontal(Colors.red_to_white, "❌ Thời gian delay phải lớn hơn 0. Thoát chương trình.", 1))
            return
        
        if min_delay > max_delay:
            print(Colorate.Horizontal(Colors.red_to_white, "❌ Thời gian delay tối thiểu không thể lớn hơn tối đa. Thoát chương trình.", 1))
            return
        
        delay_range = (min_delay, max_delay)
        print(Colorate.Horizontal(Colors.green_to_white, f"✅ Đã set delay: {min_delay}-{max_delay} giây", 1))
        
    except ValueError:
        print(Colorate.Horizontal(Colors.red_to_white, "❌ Thời gian delay phải là số nguyên. Thoát chương trình.", 1))
        return

    processes = []
    for i in range(num_accounts):
        print(Colorate.Horizontal(Colors.cyan_to_blue, f"\n📝 NHẬP THÔNG TIN CHO TÀI KHOẢN {i+1}", 1))
        print(Colorate.Horizontal(Colors.yellow_to_green, "=" * 50, 1))
        
        cookie = input(Colorate.Horizontal(Colors.cyan_to_blue, "🍪 Nhập Cookie: ", 1)).strip()
        if not cookie:
            print(Colorate.Horizontal(Colors.red_to_white, "❌ Cookie không được để trống. Bỏ qua tài khoản này.", 1))
            continue
        
        cl = check_live(cookie)
        if cl["status"] == "success":
            print(Colorate.Horizontal(Colors.green_to_white, f"✅ Tài khoản Facebook: {cl['name']} (ID: {cl['user_id']}) - Cookie Sống!", 1))
        else:
            print(Colorate.Horizontal(Colors.red_to_white, f"❌ Lỗi: {cl['msg']}. Bỏ qua tài khoản này.", 1))
            continue

        try:
            messenger = Messenger(cookie)
            print(Colorate.Horizontal(Colors.cyan_to_blue, f"\n🔄 Đang lấy danh sách box cho tài khoản {cl['name']}...", 1))
            result = messenger.get_thread_list(limit=100)
            
            if "error" in result:
                print(Colorate.Horizontal(Colors.red_to_white, f"❌ Lỗi: {result['error']}. Bỏ qua tài khoản này.", 1))
                continue
            
            threads_list = result['threads']
            if not threads_list:
                print(Colorate.Horizontal(Colors.red_to_white, "❌ Không tìm thấy box nào. Bỏ qua tài khoản này.", 1))
                continue
            
            # Hiển thị danh sách box với Rich Table
            display_threads_table(threads_list, cl['name'])
            
            raw = input(Colorate.Horizontal(Colors.yellow_to_green, "🔸 Nhập số thứ tự box muốn chạy (VD: 1,3): ", 1))
            selected = parse_selection(raw, len(threads_list))
            if not selected:
                print(Colorate.Horizontal(Colors.red_to_white, "❌ Không chọn box nào! Bỏ qua tài khoản này.", 1))
                continue
            
            selected_ids = [threads_list[i - 1]['thread_id'] for i in selected]
            selected_names = [threads_list[i - 1]['thread_name'] or 'Không có tên' for i in selected]
            
            file_txt = input(Colorate.Horizontal(Colors.cyan_to_blue, "📂 Nhập tên file .txt chứa ngôn: ", 1)).strip()
            try:
                message_text = load_file(file_txt)
                print(Colorate.Horizontal(Colors.green_to_white, f"✅ Đã tải nội dung từ {file_txt}", 1))
            except Exception as e:
                print(Colorate.Horizontal(Colors.red_to_white, f"❌ Lỗi: {str(e)}. Bỏ qua tài khoản này.", 1))
                continue
            
            # Sử dụng màu gradient có sẵn thay vì magenta_to_blue
            print(Colorate.Horizontal(Colors.purple_to_red, f"\n🚀 Khởi động treo ngôn cho tài khoản {cl['name']}...", 1))
            p = multiprocessing.Process(
                target=start_spam,
                args=(cookie, cl['name'], cl['user_id'], selected_ids, selected_names, message_text, delay_range)
            )
            processes.append(p)
            p.start()
        
        except Exception as e:
            print(Colorate.Horizontal(Colors.red_to_white, f"❌ Lỗi tài khoản {cl['name']}: {str(e)}. Bỏ qua tài khoản này.", 1))
            continue
    
    if not processes:
        print(Colorate.Horizontal(Colors.red_to_white, "❌ Không có tài khoản nào được khởi động. Thoát chương trình.", 1))
        return
    
    success_panel = Panel.fit(
        f"✅ TẤT CẢ ACCOUNT ĐÃ KHỞI ĐỘNG THÀNH CÔNG\n"
        f"⏰ Delay được set: {delay_range[0]}-{delay_range[1]} giây\n"
        f"📊 Số lượng process: {len(processes)}\n\n"
        f"⚠️ Nhấn Ctrl+C để dừng",
        style="bold green",
        border_style="cyan"
    )
    console.print(success_panel)
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print(Colorate.Horizontal(Colors.yellow_to_green, "\n👋 Đã dừng tool. Chào tạm biệt!", 1))
        for p in processes:
            p.terminate()
        os._exit(0)

if __name__ == "__main__":
    start_multiple_accounts()