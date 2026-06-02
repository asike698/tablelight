print("--- START PERFECT UI (TRUE CHINESE) ---")
from machine import Pin, SPI
import time
import st7789
import font32 

# ==========================================
# 1. 由真实“思源黑体”重新生成的纯正 16x16 汉字点阵（包含周一到周日）
# ==========================================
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
    0x516d: b'\x00\x00\x00\x00\x00\x00\x01\x80\x01\x80\x01\x80\x01\x80\x3F\xFC\x00\x00\x00\x00\x04\x20\x04\x30\x08\x10\x18\x18\x10\x08\x30\x04'  # 六
}

def draw_zh(tft, text, x, y, color, size=1):
    current_x = x
    for char in text:
        code = ord(char)
        if code in ZH_FONTS:
            matrix = ZH_FONTS[code]
            for row in range(16):
                # 恢复正常的位移逻辑
                b1 = matrix[row * 2]
                b2 = matrix[row * 2 + 1]
                bits = (b1 << 8) | b2
                for col in range(16):
                    if bits & (1 << (15 - col)):
                        if size == 1:
                            tft.pixel(current_x + col, y + row, color)
                        else:
                            tft.fill_rect(current_x + col * size, y + row * size, size, size, color)
            current_x += 16 * size
        else:
            current_x += 10 * size

# ==========================================
# 2. 硬件初始化
# ==========================================
res = Pin(4, Pin.OUT)
res.value(1); time.sleep(0.1); res.value(0); time.sleep(0.1); res.value(1); time.sleep(0.1)

spi = SPI(2, baudrate=30000000, polarity=1, phase=1, sck=Pin(18), mosi=Pin(23))
tft = st7789.ST7789(spi, 240, 240, reset=Pin(4, Pin.OUT), dc=Pin(27, Pin.OUT), cs=Pin(5, Pin.OUT), rotation=0)
Pin(22, Pin.OUT).value(1) # 点亮背光

WHITE = 0xFFFF; BLACK = 0x0000; RED = 0xF800; ORANGE = 0xFD20; BLUE = 0x001F; GREEN = 0x07E0

try: tft.fill(WHITE)
except AttributeError: tft.fill_rect(0, 0, 240, 240, WHITE)

# ==========================================
# 3. 终极排版绘制
# ==========================================

# --- 顶部区域 ---
draw_zh(tft, "\u6b66\u6c49", 88, 5, BLACK, size=2) # 武汉
draw_zh(tft, "\u4eca\u5929", 2, 42, BLACK, size=2) # 今天
tft.text(font32, "Sun", 68, 42, BLACK, WHITE)       
draw_zh(tft, "\u660e\u5929", 122, 42, BLACK, size=2) # 明天
tft.text(font32, "Cld", 188, 42, BLACK, WHITE)

# 分隔线
tft.fill_rect(0, 76, 240, 2, BLACK) 

# --- 中部区域 ---
tft.text(font32, "12", 25, 95, RED, WHITE)
tft.text(font32, ":", 70, 95, BLACK, WHITE)
tft.text(font32, "34", 95, 95, ORANGE, WHITE)
tft.text(font32, "56", 165, 102, BLUE, WHITE)     

# 分隔线
tft.fill_rect(0, 150, 240, 2, BLACK)

# --- 底部区域 ---
tft.fill_rect(165, 152, 2, 88, BLACK) 
tft.fill_rect(0, 194, 165, 2, BLACK)  

# 日期
tft.text(font32, "06-01", 5, 156, BLACK, WHITE)     
draw_zh(tft, "\u5468\u65e5", 95, 156, BLACK, size=2) # 周日

# 温湿度
draw_zh(tft, "\u6e29", 2, 200, BLACK, size=2) # 温
tft.text(font32, "26", 36, 200, BLACK, WHITE)
draw_zh(tft, "\u6e7f", 82, 200, BLACK, size=2) # 湿
tft.text(font32, "65", 116, 200, BLACK, WHITE)

# 动图占位框
tft.fill_rect(173, 158, 58, 78, GREEN)

try: tft.show()
except AttributeError: pass
print("--- TRUE UI DONE ---")