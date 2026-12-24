import time
from machine import Pin, SoftI2C  #type: ignore
import ssd1306  #type: ignore
import network
import ntptime #type: ignore

f = open("wifi.txt", "r")
ssid = f.readline().strip()
password = f.readline().strip()
f.close()
print(ssid)
print(password)
wifi = network.WLAN(network.STA_IF)
wifi.active(True)
wifi.connect(ssid, password)
while not wifi.isconnected():
    time.sleep(1)
ntptime.settime()
i2c = SoftI2C(scl=Pin(5), sda=Pin(4))

devices = i2c.scan()
oled = ssd1306.SSD1306_I2C(128, 64, i2c)

def getMatrix(l):
    import framebuf #type: ignore
    w = len(l) * 8
    h = 8

    buf = bytearray(w * h // 8)
    fb = framebuf.FrameBuffer(buf, w, h, framebuf.MONO_HLSB)
    fb.text(l, 0, 0, 1)
    return [[fb.pixel(x, y) for x in range(w)] for y in range(h)]

def scale(factor, l):
    matrix = getMatrix(l)
    scaled = []
    temp = []
    for row in matrix:
        for item in row:
            temp.extend([item] * factor)
        for i in range(factor):
            scaled.append(temp)
        temp = []
    return scaled
def showWord(word, factor, xOffset, yOffset):
    matrix = scale(factor, word)
    for y, row in enumerate(matrix):
        for x, pixel in enumerate(row):
            if pixel == 1:
                oled.pixel(x + xOffset, y + yOffset, 1)
def showTime():
    
    now = time.localtime(time.time() - 21600)
    date = str(now[1]) + "/" + str(now[2]) + "/" + str(now[0])
    ampm = "AM" if now[3] < 12 else "PM"
    y = now[3] % 12 or 12
    if now[4] < 10:
        z = "0" + str(now[4])
    else:
        z = str(now[4])
    x = str(y) + ":"  + z
    oled.fill(0)
    showWord(x, 2, (128 - (len(x) * 8 * 2)) // 2, (64 - (8 * 2)) // 2)
    showWord(ampm, 1, (128 - (len(ampm) * 8 * 1)) // 2, (64 - (8 * 2)) // 2 + 8 * 2 + 8)
    showWord(date, 1, 0, 0)
    oled.show()
while True:
    showTime()
    time.sleep(1)
    

#space for 128 / 8 = 16 chars per line
# space for 64 / 8 = 8 chars per column




