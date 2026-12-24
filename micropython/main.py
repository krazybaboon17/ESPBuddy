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
    oled.show()
ntptime.settime()

time = time.localtime(time.time() - 21600)

print(time)
y = str(time[3]) if time[3] < 12 else str(time[3] - 12)
x = y + ":"  + str(time[4])
i2c = SoftI2C(scl=Pin(5), sda=Pin(4))
size = 8
devices = i2c.scan()
oled = ssd1306.SSD1306_I2C(128, 64, i2c)
oled.fill(0)
showWord(x, 2, (128 - (len(x) * 8 * 2)) // 2, (64 - (8 * 2)) // 2)
oled.show()

#space for 128 / 8 = 16 chars per line
# space for 64 / 8 = 8 chars per column




