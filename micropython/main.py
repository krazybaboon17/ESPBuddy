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

time = time.localtime(time.time() - 21600)

print(time)
y = str(time[3]) if time[3] < 12 else str(time[3] - 12)
x = y + ":"  + str(time[4])
i2c = SoftI2C(scl=Pin(5), sda=Pin(4))
size = 8
devices = i2c.scan()
oled = ssd1306.SSD1306_I2C(128, 64, i2c)
oled.fill(0)
oled.text(x, (128 - (len(x) * size)) // 2, (64 - (1 * size)) // 2)
oled.show()

#space for 128 / 8 = 16 chars per line
# space for 64 / 8 = 8 chars per column
