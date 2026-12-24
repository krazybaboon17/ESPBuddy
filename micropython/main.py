import time
import gc
from machine import Pin, SoftI2C  #type: ignore
import ssd1306  #type: ignore
import network
import ntptime #type: ignore
import urequests as ur #type: ignore

button = Pin(14, Pin.IN, Pin.PULL_UP)
lastState = button.value()
f = open("wifi.txt", "r")
ssid = f.readline().strip()
password = f.readline().strip()
apiKey = f.readline().strip()
f.close()
print(ssid)
print(password)
wifi = network.WLAN(network.STA_IF)
wifi.active(True)
wifi.connect(ssid, password)
while not wifi.isconnected():
    time.sleep(1)
backend = "http://192.168.68.117:5001"
for i in range(5):
    try:
        ntptime.settime()
        break
    except OSError:
        time.sleep(1)
i2c = SoftI2C(scl=Pin(5), sda=Pin(4))
def buttonPressed():
    if button.value() == 0:
        time.sleep_ms(20)
        if button.value() == 0:
            start = time.ticks_ms()
            while button.value() == 0:
                if time.ticks_diff(time.ticks_ms(), start) >= 600:
                    while button.value() == 0:
                        time.sleep_ms(20)
                    return "long"
                time.sleep_ms(20)
            return "short"
    return None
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
def getLocation():
    url = "http://ip-api.com/json/?fields=lat,lon,city"
    gc.collect()
    response = ur.get(url)
    data = response.json()
    response.close()
    return data["lat"], data["lon"], data["city"]
def showArrows(x, y, up):
    for i in range(8):
        oled.pixel(x + 2, y + i, 1)
    if up:
        oled.pixel(x + 1, y + 1, 1)
        oled.pixel(x + 3, y + 1, 1)
        oled.pixel(x, y + 2, 1)
        oled.pixel(x + 4, y + 2, 1)
    else:
        oled.pixel(x + 1, y + 6, 1)
        oled.pixel(x + 3, y + 6, 1)
        oled.pixel(x, y + 5, 1)
        oled.pixel(x + 4, y + 5, 1)
    
def showDeg(x, y):
    oled.pixel(x, y, 1)
    oled.pixel(x, y + 1, 1)
    oled.pixel(x + 1, y + 2, 1)
    oled.pixel(x + 2, y + 2, 1)
    oled.pixel(x + 3, y + 1, 1)
    oled.pixel(x + 3, y, 1)
    oled.pixel(x + 2, y - 1, 1)
    oled.pixel(x + 1, y - 1, 1)
def showWeather():
    lat, lon, city = getLocation()
    url = url = (
        "http://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&current=temperature_2m"
        "&daily=temperature_2m_max,temperature_2m_min"
        "&temperature_unit=fahrenheit"
        "&timezone=auto"
        "&forecast_days=1"
    )
    response = ur.get(url)
    data = response.json()
    response.close()
    current = data["current"]["temperature_2m"]
    high = data["daily"]["temperature_2m_max"][0]
    low = data["daily"]["temperature_2m_min"][0]
    oled.fill(0)
    # bru unicode symbols for arrows dont show
    #showWord("Max: " + str(int(high)), 1, 0, 0)
    #showWord("Min: " + str(int(low)), 1, 128 - (len("Min: " + str(low)) * 8), 0)
    showArrows(0, 0, True)
    showWord(str(int(high)), 1, 8, 0)
    showArrows(123, 0, False)
    showWord(str(int(low)), 1, 120 - (len(str(int(low))) * 8), 0)
    showWord(str(int(current)), 2, (128 - (len(str(int(current))) * 8 * 2)) // 2, 24)
    showDeg(64 + (len(str(int(current))) * 8) + 2, 25)
    showWord(city, 1, (128 - (len(city) * 8 * 1)) // 2, 64 - 8)
    oled.show()
pomoMode = "work"
pomoRemain = 25 * 60
pomoRunning = True
def pomodoro():
    global pomoMode, pomoRemain, pomoRunning
    if pomoMode == "work":
        total = 25 * 60
    elif pomoMode == "break":
        total = 5 * 60

    if pomoRunning:
        if pomoRemain > 0:
            pomoRemain -= 1
        else:
            if pomoMode == "work":
                pomoMode = "break"
                pomoRemain = 5 * 60
            elif pomoMode == "break":
                pomoMode = "work"
                pomoRemain = 25 * 60
    mins = pomoRemain // 60
    secs = pomoRemain % 60
    timerStr = str(mins) + ":" + (str(secs) if secs >= 10 else "0" + str(secs))
    if pomoRunning:
        label = pomoMode
    else:
        label = "paused"
    oled.fill(0)
    showWord(label, 1, (128 - (len(label) * 8 * 1)) // 2, 0)
    showWord(timerStr, 2, (128 - (len(timerStr) * 8 * 2)) // 2, 24)

    workbar  = int(((total - pomoRemain) / total) * 124)
    oled.rect(2, 52, 124, 10, 1)
    if workbar > 0:
        oled.fill_rect(2, 52, workbar, 10, 1)
    oled.show()
    


i = 0
lastUpdate = 0
needsUpdate = True

while True:
    now = time.ticks_ms()
    press = buttonPressed()
    if press == "short":
        i = (i + 1) % 3
        needsUpdate = True
    elif press == "long" and i == 2:
        pomoRunning = not pomoRunning
        needsUpdate = True
    if i == 0 and (needsUpdate or time.ticks_diff(now, lastUpdate) >= 1000):
        showTime()
        lastUpdate = now
        needsUpdate = False
    elif i == 1 and (needsUpdate or time.ticks_diff(now, lastUpdate) >= 600000):
        showWeather()
        lastUpdate = now
        needsUpdate = False
    elif i == 2 and (needsUpdate or time.ticks_diff(now, lastUpdate) >= 1000):
        pomodoro()
        lastUpdate = now
        needsUpdate = False
    time.sleep_ms(20)

    
    
    

#space for 128 / 8 = 16 chars per line
# space for 64 / 8 = 8 chars per column




