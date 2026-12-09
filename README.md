ESP32 Motion Detection & Instant Alert 
An autonomous, low-cost IoT edge security appliance built on an ESP32 microcontroller and an HC-SR501 Passive Infrared (PIR) sensor. Written in MicroPython, the device monitors for physical movement and sends mobile push notifications via the ntfy.sh REST API which needs no inbound firewall ports, no static IP configuration, and is free to use

Overview
Uses real time edge detection by continuously polling thermal infrared changes using rising edge detection (0 -> 1)
Has a cooldown (30 seconds) so people in a room don't keep triggering alerts
Waits 30 seconds to allow the PIR sensors to stabilize against the ambient room temp before arming
Automatically detects Wi-Fi drops inside the main loop and re-establishes WLAN connection without needing a hardware reset

Network Architecture
This appliance operates only as an Outbound HTTP/HTTPS Client instead of a inbound web server
I used Outbound Client Architecture because there is no attack surface because there are no open listening ports exposed on the local network and there is seamless NAT traversal because the Outbound HTTPS POST requests go across home, campus, and enterprise NAT firewalls automatically without port forwarding or Dynamic DNS
HC-SR501 PIR Motion sensor connected to Pin 13, Ground, and VIN Power.

Hardware and Software Requirements
Bill of Materials: ESP32, HC-SR501 PIR Motion Sensor, Solderless Breadboard, Jumper Wires, USB Data Cable/Power Supply
Software and Firmware Dependencies
Firmware: MicroPython for ESP32
Built-in MicroPython Libraries
  Network (WLAN STA_IF)
  Machine (Pin GPIO control)
  Time (cooldown timers and delays)
  urequests (HTTP/HTTPS REST POST client)
Mobile Client: ntfy app installed on iOS

Installation, Configuration and Deployment
Set up mobile ntfy topic:
  install the ntfy app on your smartphone
  open the app and subscribe to a topic and enter a hard to guess topic string
Clone this repository
  git clone https://github.com/IanDoobz1059/esp32_motion_detector
  cd esp32_motion_detector
Flash MicroPython onto the ESP32
configure credentials in motion_detector.py
update the SSID, PASSWORD, and NTFY_TOPIC
Deploy on the ESP32 and save it as main.py

Starting, Operating, and Testing the Appliance
Starting and Normal Operation
  Plug the ESP32 into an 5V USB power source
  Phase 1 - The ESP32 connects to the wifi
  phase 2 - warmup, the system waits 30 seconds while the HC-SR501 calibrates to room thermal levels, avoid standing infront of the sensor during this time
  phase 3 - armed monitoring, once armed the device polls GPIO 13 every 200ms. When motion triggers, it sends an HTTPS POST request to https://ntfy.sh/<NTFY_TOPIC> and enters a 30 second cooldown
End to End verification test
Open the serial monitor in Thonny and press start
Confirm that the sensor prints: Connecting to Wi-Fi, Wi-Fi connected! IP: _____, Stabilizing PIR sensor for 30 seconds..., System armed and monitoring for motion...
wave your hand infront of the sensor
confirm that the console prints: Motion Detected! Dispatching Alert, Instant ntfy alert delivered!
confirm that the push notification arrives on your phone
wave your hand within the 30 seconds and make sure the console prints: Motion detected, but system is in cooldown without sending another notification

Logging and Troubleshooting
Connecting to Wi-Fi (hangs). It is unable to connect to the SSID, Check SSID and password and broadcasts 2.4 GHz
System armed and monitoring for action. Device is active and polling the GPIO pin
Instant ntfy alert delivered!. ntfy.sh returned HTTP 200 OK
failed to send alert. Status code:. Upstream API rejected request. make sure NTFY_TOPIC contains no spaces or illegal URL characters
Network error sending alert:[Errno ...]. DNS, TLS, or socket timeout. Verify router internet accesss, socket automatically closes and retries on next event

Common Hardware and Software Issues
Sensor triggers non-stop false alarms even in an empty room
  The HC-SR501 VCC pin is connected to 3V3 instead of VIN, causing unstable voltage, or the Time delay is too high
  move the red VCC wire to the ESP 32 VIN pin
ESP32 crashes with ENOMEM (Out of Memory) after sending several alerts
  Unclosed HTTP sockets exhausting the ESP32's limited RAM
  make sure response.close() is always called inside send_ntfy_alert()
Serial Log shows Instant ntfy alert delivered!, but no notification appears on phone
  Topic name mismatch or mobile battery optimization blocking background notifications or notifications disabled
  Confirm the topic string matches the exact spelling (case-sensitive) subscribed in your phone's ntfy app, and disable battery restrictions for ntfy in your phones settings and make sure your phones notification settings are turned on
