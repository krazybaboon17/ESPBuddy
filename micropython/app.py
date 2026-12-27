import time
import gc
from machine import Pin, SoftI2C  #type: ignore
import ssd1306  #type: ignore
import network #type: ignore
import ntptime #type: ignore
import urequests as ur #type: ignore
import urandom #type: ignore
import socket

running = True

s1 = Pin(14, Pin.IN, Pin.PULL_UP)
s2 = Pin(12, Pin.IN, Pin.PULL_UP)
s3 = Pin(13, Pin.IN, Pin.PULL_UP)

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
ip = wifi.ifconfig()[0]
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

s.bind((ip, 80))
s.listen(1)
s.setblocking(False)
for i in range(5):
    try:
        ntptime.settime()
        break
    except OSError:
        time.sleep(1)
i2c = SoftI2C(scl=Pin(5), sda=Pin(4))
def buttonPressed():
    values = [1 - s1.value(), 1 - s2.value(), 1 - s3.value()]
    if values == [0, 0, 0]:
        return 0
    elif values == [0, 0, 1]:
        return 1
    elif values == [0, 1, 0]:
        return 2
    elif values == [0, 1, 1]:
        return 3
    elif values == [1, 0, 0]:
        return 4
    elif values == [1, 0, 1]:
        return 5
    elif values == [1, 1, 0]:
        return 6
    elif values == [1, 1, 1]:
        return 7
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

def stopwatch():
    global i
    pausedStopwatch = False
    start = time.ticks_ms()
    elapsed = 0
    running = True
    
    while running:
        now = time.ticks_ms()
        button = buttonPressed()
        if button == 7:
            pausedStopwatch = True
        elif button == 3:
            pausedStopwatch = False
        else:
            i = button
            running = False
            break
        
        if not pausedStopwatch:
            if time.ticks_diff(now, start) >= 1000:
                elapsed += 1
                start = now
        mins = elapsed //60
        secs = elapsed % 60
        timerStr = str(mins) + ":" + (str(secs) if secs >= 10 else "0" + str(secs))
        if pausedStopwatch:
            label = "paused"
        else:
            label = "stopwatch"
        oled.fill(0)
        showWord(label, 1, (128 - (len(label) * 8 * 1)) // 2, 0)
        showWord(timerStr, 2, (128 - (len(timerStr) * 8 * 2)) // 2, 24)
        oled.show()
        time.sleep_ms(20)
def quote():
    f = open("quotes.txt", "r")
    useless = f.readline()
    text = f.read().strip().split("\n")
    f.close()
    oled.fill(0)
    quotes = [text[i] for i in range(0, len(text), 2)]
    authors = [text[i] for i in range(1, len(text), 2)]
    num = urandom.getrandbits(8) % len(quotes)
    theChosenOne = quotes[num]
    theChosenOneAuthor = authors[num]
    theChosenOneList = theChosenOne.split(" ")
    theChosenOneAuthorList = theChosenOneAuthor.split(" ")
    chars = 0
    x = 0
    y = 0
    for word in theChosenOneList:
        if chars + len(word) <= 16:
            oled.text(word + " ", x, y)
            chars += len(word) + 1
            x += len(word) * 8 + 8
        else:
            x = 0
            y += 10
            chars = len(word) + 1
            oled.text(word + " ", x, y)
            x += len(word) * 8 + 8
    if y + 18 <= 64:
        oled.text("- " + theChosenOneAuthor, 0, y + 10)
    oled.show()

        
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
remain = 0
total = 0
trun = False
finished = False
num = 1
def timer():



    global remain, total, trun, num, finished
    
    if trun:
        if remain > 0:
            remain -= 1
        else:
            trun = False
            finished = True

    if finished:
        oled.fill(num)
        if num == 1:
            num = 0
        else:
            num = 1
        oled.show()
        return

    mins = remain // 60
    secs = remain % 60
    timerStr = str(mins) + ":" + (str(secs) if secs >= 10 else "0" + str(secs))
    oled.fill(0)
    oled.text(ip, 128 - (len(ip) * 8), 0)
    showWord(timerStr, 2, (128 - (len(timerStr) * 8 * 2)) // 2, 24)
    if trun:
        oled.text("running", (128 - (len("running") * 8))//2, 54)
    if  not trun:
        oled.text("paused", (128 - (len("paused") * 8)) // 2, 54)
    oled.show()
todos = []
try:
    f = open("todos.txt", "r")
    todos = [line.strip() for line in f.readlines()]
except OSError:
    pass
f.close()
def todo():
    oled.fill(0)
    for idx, task in enumerate(todos):
        oled.text(task.strip(), 0, idx * 10)
    oled.show()
    
i = 0
lastUpdate = 0
needsUpdate = True
lastPress = -1

rawPress = buttonPressed()
settled = -1
lastSwitchTime = time.ticks_ms()
val = ""
while True:
    try:
        conn, addr = s.accept()
        conn.settimeout(1.0)
        request = conn.recv(512).decode()
        if "GET /?m=" in request:
            val = request.split("GET /?m=")[1].split(" ")[0]
            try:
                val = int(val)
                remain = int(val) * 60
                total = remain
                trun = True
                needsUpdate = True
            except ValueError:
                pass
            finished = False
        if "GET /?todo=" in request:
            task = request.strip().split("GET /?todo=")[1].split(" ")[0]
            task = task.replace("+", " ").replace("%20", " ")
            if task:
                todos.append(task)
            try:
                f = open("todos.txt", "a")
                f.write(task + "\n")
                f.close()
            except OSError:
                pass
        if "GET /?del=" in request:
            try:
                delind = int(request.split("GET /?del=")[1].split(" ")[0])
                todos.pop(delind)
                f = open("todos.txt", "w")
                f.write("\n".join(todos) + "\n")
                f.close()
            except (ValueError, IndexError):
                pass
        itemsHtml = ""
        for ind, task, in enumerate(todos):
            itemsHtml += f"<li>{task} <a href='/?del={ind}'>Delete</a></li>"
        if not itemsHtml:
            itemsHtml = "<li>No tasks</li>"
        html = (
            "<h3>Timer</h3>"
            "<form><input name='m' type='number' placeholder='mins'><button>Set</button></form>"
            "<h3>To-Do</h3>"
            "<form><input name='todo' type='text' placeholder='new task'><button>Add</button></form>"
            f"<ul>{itemsHtml}</ul>"
        )
        response = "HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nConnection: close\r\n\r\n" + html
        conn.sendall(response)
        #val = request.split("GET /?m=")[1].split(" ")[0]
        conn.close()
        gc.collect()
    except OSError:
        pass
    now = time.ticks_ms()
    press = buttonPressed()
    if press != rawPress:
        rawPress = press
        lastSwitchTime = now
    if time.ticks_diff(now, lastSwitchTime) >= 350 and rawPress != settled:
        settled = rawPress
        if settled == 7:
            if i == 2:
                pomoRunning = not pomoRunning
                needsUpdate = True
            elif i == 4:
                needsUpdate = True
            elif i == 5:
                needsUpdate = True
                if buttonPressed() == 7:
                    trun = not trun
                finished = False
        else:
            if settled != i:
                i = settled
                if i == 2:
                    pomoMode = "work"
                    pomoRemain = 25 * 60
                    pomoRunning = True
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
    elif i == 3 and (needsUpdate or time.ticks_diff(now, lastUpdate) >= 1000):
        stopwatch()
        lastUpdate = now
        needsUpdate = False
    elif i == 4 and (needsUpdate or needsUpdate or time.ticks_diff(now, lastUpdate) >= 600000):
        quote()
        lastUpdate = now
        needsUpdate = False
    elif i == 5 and (needsUpdate or time.ticks_diff(now, lastUpdate) >= 1000):
        timer()
        
        lastUpdate = now
        needsUpdate = False
    elif i == 6 and (needsUpdate or time.ticks_diff(now, lastUpdate) >= 1000):
        todo()
        lastUpdate = now
        needsUpdate = False
    time.sleep_ms(20)

    
    
    

#space for 128 / 8 = 16 chars per line
# space for 64 / 8 = 8 chars per column



