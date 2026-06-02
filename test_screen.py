print("--- TEST FONT ---")
from machine import Pin, SPI
import time
import st7789
import font32 

print("1. Init Hardware...")
res = Pin(4, Pin.OUT)
res.value(1)
time.sleep(0.1)
res.value(0)
time.sleep(0.1)
res.value(1)
time.sleep(0.1)

spi = SPI(2, baudrate=30000000, polarity=1, phase=1, sck=Pin(18), mosi=Pin(23))

tft = st7789.ST7789(
    spi,
    240,
    240,
    reset=Pin(4, Pin.OUT),
    dc=Pin(27, Pin.OUT),
    cs=Pin(5, Pin.OUT), 
    rotation=0
)

Pin(22, Pin.OUT).value(1)

print("2. Drawing Text...")
try:
    tft.fill(0x0000) 
except AttributeError:
    tft.fill_rect(0, 0, 240, 240, 0x0000)

try:
    # »­×Ö£¡
    tft.text(font32, "12:34", 60, 100, 0xFFFF, 0x0000)
    print("-> SUCCESS! Text command sent.")
except Exception as e:
    print("-> ERROR: ", e)

try:
    tft.show()
except AttributeError:
    pass

print("--- DONE ---")