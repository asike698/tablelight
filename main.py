"""
桌面天气时钟 (MicroPython )
"""
from machine import Pin, SPI
import network
import time
import json
import st7789
import font32
import ntptime

print("--- SYSTEM START ---")
try:
    import urequests as requests
    print("Module 'urequests' loaded.")
except ImportError:
    print("ERROR: Missing module 'urequests'! Please install it.")

ZH_FONTS = {
    0x6b66: b'\x00\x00\x00\x00\x00\x00\x00\x40\x1F\x48\x00\x44\x00\x40\x3F\xFC\x06\x20\x16\x20\x17\xA0\x16\x20\x16\x20\x16\x24\x17\x94\x1F\x14', # 武
    0x6c49: b'\x00\x00\x00\x00\x00\x00\x00\x00\x1B\xFC\x09\x04\x01\x08\x01\x08\x30\x88\x00\x90\x00\x90\x08\x60\x08\x60\x18\x60\x11\x90\x23\x0C', # 汉
    0x4eca: b'\x00\x00\x00\x00\x00\x00\x01\x80\x03\x80\x02\x40\x04\x20\x08\x10\x37\xEC\x20\x04\x00\x00\x1F\xF0\x00\x10\x00\x30\x00\x20\x00\x60', # 今
    0x5929: b'\x00\x00\x00\x00\x00\x00\x00\x00\x3F\xFC\x01\x00\x01\x00\x01\x00\x01\x00\x3F\xFC\x01\x80\x01\x80\x03\x40\x02\x60\x0C\x30\x18\x18', # 天
    0x660e: b'\x00\x00\x00\x00\x00\x00\x00\x00\x3E\xFC\x22\x84\x22\x84\x22\xFC\x3E\x84\x22\x84\x22\x84\x22\xFC\x3E\x84\x21\x04\x01\x04\x03\x04', # 明
    0x5468: b'\x00\x00\x00\x00\x00\x00\x00\x00\x1F\xF8\x10\x88\x17\xE8\x10\x88\x10\x88\x17\xF8\x10\x08\x17\xE8\x14\x28\x14\x28\x27\xE8\x24\x08', # 周
    0x6e29: b'\x00\x00\x00\x00\x00\x00\x00\x00\x1B\xF8\x02\x08\x03\xF8\x02\x08\x32\x08\x1B\xF8\x00\x00\x0B\xFC\x0A\xA4\x12\xA4\x12\xA4\x27\xFC', # 温
    0x6e7f: b'\x00\x00\x00\x00\x00\x00\x00\x00\x1B\xF8\x0A\x08\x03\xF8\x22\x08\x32\x08\x13\xF8\x00\xA0\x02\xA4\x1A\xA4\x12\xA8\x30\xA0\x27\xFC', # 湿
    0x65e5: b'\x00\x00\x00\x00\x00\x00\x00\x00\x1F\xF8\x18\x08\x18\x08\x18\x08\x18\x08\x1F\xF8\x18\x08\x18\x08\x18\x08\x18\x08\x18\x08\x1F\xF8', # 日
    0x4e00: b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x3F\xFC\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00', # 一
    0x4e8c: b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x1F\xF8\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x3F\xFC\x00\x00', # 二
    0x4e09: b'\x00\x00\x00\x00\x00\x00\x00\x00\x1F\xF8\x00\x00\x00\x00\x00\x00\x00\x00\x0F\xF0\x00\x00\x00\x00\x00\x00\x00\x00\x3F\xFC\x00\x00', # 三
    0x56db: b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x3F\xFC\x22\x44\x22\x44\x22\x44\x26\x44\x24\x54\x2C\x74\x20\x04\x20\x04\x3F\xFC\x20\x04', # 四
    0x4e94: b'\x00\x00\x00\x00\x00\x00\x00\x00\x1F\xF8\x01\x00\x03\x00\x02\x00\x1F\xF0\x02\x10\x02\x10\x06\x10\x04\x10\x04\x10\x3F\xFC\x00\x00', # 五
    0x516d: b'\x00\x00\x00\x00\x00\x00\x01\x80\x01\x80\x01\x80\x01\x80\x3F\xFC\x00\x00\x00\x00\x04\x20\x04\x30\x08\x10\x18\x18\x10\x08\x30\x04', # 六
    0x52a0: b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x40\x1F\xFC\x10\x84\x10\x84\x10\x84\x11\x04\x12\x04\x14\x04\x18\x04\x10\x04\x20\x04\x40\x04', # 加
    0x8f7d: b'\x00\x00\x00\x00\x00\x00\x02\x00\x02\x00\x7F\xFC\x04\x40\x04\x40\x0F\xF0\x18\x10\x2F\xF8\x48\x10\x8F\xF0\x18\x10\x28\x10\x4F\xF0'  # 载
}

WHITE = 0xFFFF; BLACK = 0x0000; RED = 0xF800; ORANGE = 0xFD20; BLUE = 0x001F; GREEN = 0x07E0
WEEK_DICT = {0: "\u4e00", 1: "\u4e8c", 2: "\u4e09", 3: "\u56db", 4: "\u4e94", 5: "\u516d", 6: "\u65e5"}

def draw_zh(tft, text, x, y, color, size=1):
    current_x = x
    for char in text:
        code = ord(char)
        if code in ZH_FONTS:
            matrix = ZH_FONTS[code]
            for row in range(16):
                bits = (matrix[row * 2] << 8) | matrix[row * 2 + 1]
                for col in range(16):
                    if bits & (1 << (15 - col)):
                        if size == 1:
                            tft.pixel(current_x + col, y + row, color)
                        else:
                            tft.fill_rect(current_x + col * size, y + row * size, size, size, color)
            current_x += 16 * size
        else:
            current_x += 10 * size

def load_config(filepath="config.json"):
    print("Loading config...")
    try:
        with open(filepath, 'r') as f:
            return json.loads(f.read())
    except Exception as e:
        print("ERROR load_config:", e)
        return None

def connect_wifi(ssid, password):
    print("Connecting to WiFi:", ssid)
    wlan = network.WLAN(network.STA_IF)
    wlan.active(False)  
    time.sleep(0.5)     
    wlan.active(True)   
    wlan.disconnect()   
    time.sleep(0.5)

    if not wlan.isconnected():
        wlan.connect(ssid, password)
        timeout = 15  
        while not wlan.isconnected() and timeout > 0:
            print("..")
            time.sleep(1)
            timeout -= 1
    
    if wlan.isconnected():
        # 把 DNS 修改为 114.114.114.114，解决热点断网！
        ip_info = wlan.ifconfig()
        wlan.ifconfig((ip_info[0], ip_info[1], ip_info[2], '114.114.114.114'))
        print("WiFi Connected! IP:", wlan.ifconfig()[0], "DNS:", wlan.ifconfig()[3])
        return True
    else:
        print("ERROR: WiFi Timeout! Please check config.json")
        return False

def sync_time():
    print("Syncing time...")
    ntptime.host = "ntp.aliyun.com"
    for i in range(3):
        try:
            ntptime.settime()
            print("NTP Time Sync OK!")
            return
        except Exception as e:
            print(f"NTP retry {i+1}...", e)
            time.sleep(1)
    print("ERROR: NTP Sync failed completely.")

def get_weather(api_key, city):
    print("Fetching weather data...")
    url = f"http://api.seniverse.com/v3/weather/daily.json?key={api_key}&location={city}&language=en&unit=c&start=0&days=2"
    try:
        response = requests.get(url)
        json_data = response.json()
        response.close()
        daily_forecast = json_data["results"][0]["daily"]
        print("Weather Data OK!")
        return daily_forecast
    except Exception as e:
        print("ERROR Fetch weather:", e)
        return None

# ==========================================
print("Init Hardware...")
res = Pin(4, Pin.OUT)
res.value(1); time.sleep(0.1); res.value(0); time.sleep(0.1); res.value(1); time.sleep(0.1)
spi = SPI(2, baudrate=30000000, polarity=1, phase=1, sck=Pin(18), mosi=Pin(23))
tft = st7789.ST7789(spi, 240, 240, reset=Pin(4, Pin.OUT), dc=Pin(27, Pin.OUT), cs=Pin(5, Pin.OUT), rotation=0)
Pin(22, Pin.OUT).value(1) 

tft.fill(WHITE)
draw_zh(tft, "\u52a0\u8f7d...", 90, 110, BLACK, size=2) # "加载..."

config = load_config()
if config and connect_wifi(config['wifi_ssid'], config['wifi_password']):
    sync_time()
    
# 绘制静态 UI
tft.fill(WHITE)
draw_zh(tft, "\u6b66\u6c49", 88, 5, BLACK, size=2) 
draw_zh(tft, "\u4eca\u5929", 2, 42, BLACK, size=2) 
draw_zh(tft, "\u660e\u5929", 122, 42, BLACK, size=2) 
tft.fill_rect(0, 76, 240, 2, BLACK) 
tft.text(font32, ":", 70, 95, BLACK, WHITE) 
tft.fill_rect(0, 150, 240, 2, BLACK) 
tft.fill_rect(165, 152, 2, 88, BLACK) 
tft.fill_rect(0, 194, 165, 2, BLACK)  
draw_zh(tft, "\u5468", 90, 156, BLACK, size=2) 
draw_zh(tft, "\u6e29", 2, 200, BLACK, size=2) 
draw_zh(tft, "\u6e7f", 82, 200, BLACK, size=2) 
tft.fill_rect(173, 158, 58, 78, GREEN)

print("Entering Main Loop...")
last_weather_update = 0

while True:
    current_time = time.localtime(time.time() + 28800)
    year, month, day, hour, minute, second, weekday, yearday = current_time
    
    str_hour = "{:02d}".format(hour)
    str_min = "{:02d}".format(minute)
    str_sec = "{:02d}".format(second)
    str_date = "{:02d}-{:02d}".format(month, day)
    
    tft.text(font32, str_hour, 25, 95, RED, WHITE)
    tft.text(font32, str_min, 95, 95, ORANGE, WHITE)
    tft.text(font32, str_sec, 165, 102, BLUE, WHITE)
    tft.text(font32, str_date, 5, 156, BLACK, WHITE)
    
    zh_weekday = WEEK_DICT[weekday]
    draw_zh(tft, zh_weekday, 122, 156, BLACK, size=2)
    
    if time.time() - last_weather_update > 900:
        weather_data = None
        if config:
            weather_data = get_weather(config['weather_api_key'], config['city'])
            
        if weather_data:
            today_data = weather_data[0]
            tomorrow_data = weather_data[1]
            
            tft.fill_rect(68, 42, 50, 32, WHITE)
            tft.text(font32, today_data['text_day'][:3], 68, 42, BLACK, WHITE) 
            
            tft.fill_rect(188, 42, 50, 32, WHITE)
            tft.text(font32, tomorrow_data['text_day'][:3], 188, 42, BLACK, WHITE) 
            
            tft.fill_rect(36, 200, 45, 32, WHITE)
            tft.text(font32, today_data['high'], 36, 200, BLACK, WHITE) 
            
            tft.fill_rect(116, 200, 45, 32, WHITE)
            tft.text(font32, today_data['humidity'], 116, 200, BLACK, WHITE) 
            
        last_weather_update = time.time()

    time.sleep(0.5)