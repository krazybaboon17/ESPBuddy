# ESPBuddy

A small but useful desk companion that gives you information that is essential at a quick glance!

# Project Overview

Microcontroller: ESP8266

Output: OLED 0.96 Inch Display

Input: 3 switches that you can set to a binary number that evaluates to a decimal number from 0 - 7 inclusive

3D Model: The enclosure is split into two parts, one for the microcontroller and one for the screen, connected via friction fit.

Firmware: Micropython

Modes:

0: Time

1: Weather

2: Pomodoro Timer

3: Stopwatch

4: Quotes

5: Timer

6: To Do List

For options 5 and 6, the microcontroller hosts a HTML page where you can edit the parameters.

# Wiring

GND on ESP8266 connected to one terminal on each switch and GND on OLED

3V3 on ESP8266 connected to VCC on OLED

Switches connected to pin 12 13 and 14 on ESP8266

SCK on OLED connected to pin 5

SDA on OLED connected to pin 4

# Setup
(assume you have all parts)

Make a new file with first line as your SSID and second as your password called wifi.txt

Flash compiled code of app.py into microcontroller

```bash 
ampy --port /dev/tty.usbserial-someNum(for me twas 110) put app.py main.py quotes.txt wifi.txt
```

Press RST button on microcontroller

Plug in everything, put it into the enclosure and badabing badaboom! 

# Pictures

IRL:
<img width="4032" height="3024" alt="IMG_2092-2" src="https://github.com/user-attachments/assets/8231137d-8c40-4d0a-bec3-3c0aaaaba90f" />
Sliced:
<img width="1920" height="1080" alt="Screenshot 2026-12-27 at 11 55 41 AM" src="https://github.com/user-attachments/assets/09a56712-e20d-408f-b959-86ec805597a3" />

# Demo Video

https://youtu.be/q5AcyoWNN0I?si=Nq6FKZGy7ECoXO5c

# AI Disclosure

I very minimally used AI on this project. The thing I used AI on is to help me understand why the GitHub API  wasn't working (The response overloaded the ram of my microcontroller) and to plan which modes I should put on the screen, although the final decision was made by me. I also used AI to help me setup the PyMakr extension in VsCode. 

# Printer Settings

I used the Bambu Lab P1S and used all default settings but I turned on supports. You can use Auto-Orient and Arrange but then the oled screen part, lay it on the face of the oled screen, as shown in the picture of the sliced model.

# Notes

This was my first time writing code for a microcontroller by hand and it was very rewarding even though it took a while! Somehow the 3D model worked first try!


