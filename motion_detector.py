import network
import time
from machine import Pin
import urequests

# The Configuration
SSID = "Young 2.4"
PASSWORD = "20Young26"
NTFY_TOPIC = "motion_detector_ian_young_house"

# Hardware and Timing Settings
PIR_PIN = 13
WARMUP_SECONDS = 30 # The PIR module needs around 30 seconds on boot to stabilize
COOLDOWN_SECONDS = 30 # Prevents duplicate alerts if someone stays in that room

pir = Pin(PIR_PIN, Pin.IN)

# Connect to Wifi
def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("Connecting to Wi-Fi...")
        wlan.connect(SSID, PASSWORD)
        while not wlan.isconnected():
            time.sleep(.5)
    print("Wi-Fi Connected! IP:", wlan.ifconfig()[0])

# Send alert
def send_ntfy_alert():
    url = f"https://ntfy.sh/{NTFY_TOPIC}"
    headers = {
        "Title": "Motion Detected!",
        "Priority": "high",
        "Tags": "rotating_light"
    }
    try:
        response = urequests.post(
            url,
            data="Alert: Movement Detected",
            headers=headers
        )
        if response.status_code == 200:
            print("Instant ntfy alert delivered!")
        else:
            print("Failed to send alert. Status code:", response.status_code)
            response.close()
    except Exception as e:
        print("Network error sending alert:", e)

# Main Execution
connect_wifi()

print(f"Stabilizing PIR sensor for {WARMUP_SECONDS} seconds...")
time.sleep(WARMUP_SECONDS)
print("System armed and looking for motion...")

last_state = 0
last_alert_time = 0

while True:
    # Auto-reconnect if Wi-Fi drops
    if not network.WLAN(network.STA_IF).isconnected():
        connect_wifi()
        
    current_state = pir.value()
    current_time = time.time()
    
    if current_state == 1 and last_state == 0:
        if (current_time - last_alert_time) >= COOLDOWN_SECONDS:
            print("Motion Detected! Sending Alert...")
            send_ntfy_alert()
            last_alert_time = current_time
        else:
            print("Motion detected, but system is in cooldown")
    
    last_state = current_state
    time.sleep(.2)


