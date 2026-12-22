
from machine import Pin, time_pulse_us, I2C
import time
import ssd1306
import network
import json
from umqtt.simple import MQTTClient
from secrets import WIFI_SSID, WIFI_PASS, MQTT_USER, MQTT_PASS


# ==============================
# 超音波感測器
# ==============================
trig = Pin(18, Pin.OUT)
echo = Pin(19, Pin.IN)


# ==============================
# RGB LED
# ==============================
red = Pin(25, Pin.OUT, value=0)
green = Pin(26, Pin.OUT, value=0)
blue = Pin(27, Pin.OUT, value=0)


# ==============================
# 蜂鳴器與按鈕
# ==============================
buzzer = Pin(23, Pin.OUT, value=1)
button = Pin(32, Pin.IN, Pin.PULL_UP)


# ==============================
# OLED 螢幕
# ==============================
i2c = I2C(0, scl=Pin(22), sda=Pin(21))
oled = ssd1306.SSD1306_I2C(128, 64, i2c)


# ==============================
# 初始狀態
# ==============================
threshold = 30
reminded = False
confirmed = False
status = "idle"


# ==============================
# MQTT 設定
# ==============================
MQTT_BROKER = "mqtt.clearsky.idv.tw"
MQTT_PORT = 1883

STUDENT_ID = "D1546911"
CLIENT_ID = STUDENT_ID.encode()
TOPIC_PUB = (STUDENT_ID + "/aita/esp32/exit").encode()


def get_distance():
    """測量物體距離，單位為公分。"""

    trig.value(0)
    time.sleep_us(2)

    trig.value(1)
    time.sleep_us(10)
    trig.value(0)

    duration = time_pulse_us(echo, 1, 30000)

    if duration < 0:
        return None
    else:
        distance = 0.0343 * duration / 2
        return distance


def set_led(color):
    """根據傳入的顏色控制 RGB LED。"""

    if color == "red":
        red.value(1)
        green.value(0)
        blue.value(0)

    elif color == "green":
        red.value(0)
        green.value(1)
        blue.value(0)

    elif color == "blue":
        red.value(0)
        green.value(0)
        blue.value(1)

    else:
        red.value(0)
        green.value(0)
        blue.value(0)


def set_buzzer(state):
    """根據傳入的布林值控制蜂鳴器。"""

    if state == True:
        buzzer.value(0)
    else:
        buzzer.value(1)


def beep(times):
    """根據傳入的次數控制蜂鳴器發聲。"""

    for i in range(times):
        set_buzzer(True)
        time.sleep(0.2)

        set_buzzer(False)
        time.sleep(0.2)


def show_face():
    """顯示待機狀態的機器人笑臉。"""

    oled.fill(0)

    # 左眼與右眼
    oled.fill_rect(20, 10, 25, 20, 1)
    oled.fill_rect(83, 10, 25, 20, 1)

    # 笑臉
    oled.fill_rect(44, 40, 5, 10, 1)
    oled.fill_rect(79, 40, 5, 10, 1)
    oled.fill_rect(44, 50, 40, 5, 1)

    oled.show()


def show_items():
    """顯示出門物品提醒清單。"""

    oled.fill(0)

    oled.text("CHECK ITEMS!", 4, 0)
    oled.hline(4, 12, 120, 1)

    oled.text("1. Keys", 4, 14)
    oled.text("2. Wallet", 4, 26)
    oled.text("3. Student ID", 4, 38)
    oled.text("4. Umbrella", 4, 50)

    oled.show()


def show_confirmed():
    """顯示物品確認完成的畫面。"""

    oled.fill(0)

    for i in range(4):
        oled.line(47+i, 17, 57+i, 27, 1)
        oled.line(57+i, 27, 78+i, 6, 1)

    oled.text("ALL READY!", 24, 34)
    oled.text("Have a nice day", 4, 50)

    oled.show()


def wifi_connect():
    """連接 Wi-Fi 並回傳連線結果。"""

    print("Starting Wi-Fi...")

    wlan = network.WLAN(network.STA_IF)

    if not wlan.active():
        print("Turning on Wi-Fi...")
        wlan.active(True)

    if not wlan.isconnected():
        print("Connecting to:", WIFI_SSID)
        wlan.connect(WIFI_SSID, WIFI_PASS)

    for i in range(30):

        if wlan.isconnected():
            print("Wi-Fi connected")
            print("Wi-Fi IP:", wlan.ifconfig()[0])
            return True

        print("Waiting...", i + 1)
        print("Status:", wlan.status())

        time.sleep(1)

    print("Wi-Fi connection failed")
    return False


def mqtt_connect():
    """連接 MQTT Broker 並回傳 client。"""

    print("Connecting to MQTT...")

    client = MQTTClient(
        CLIENT_ID,
        MQTT_BROKER,
        port=MQTT_PORT,
        user=MQTT_USER,
        password=MQTT_PASS,
        keepalive=60
    )

    client.connect()

    print("MQTT connected:", MQTT_BROKER)
    print("Publish Topic:", TOPIC_PUB.decode())

    return client


# ==============================
# Wi-Fi 連線
# ==============================
try:
    wifi_connected = wifi_connect()

except Exception as e:
    print("Wi-Fi error:", e)
    wifi_connected = False


if wifi_connected:
    print("Online mode")
else:
    print("Offline mode")


# ==============================
# MQTT 連線
# ==============================
client = None

if wifi_connected:
    try:
        client = mqtt_connect()

    except Exception as e:
        print("MQTT error:", e)


last_publish = time.ticks_ms()


# ==============================
# 主程式
# ==============================
while True:

    distance = get_distance()

    if distance is not None:

        print(f"Distance: {distance:.2f} cm")

        # 待機狀態
        if distance > threshold:

            status = "idle"

            set_led("blue")
            show_face()

            reminded = False
            confirmed = False

        # 進入提醒範圍
        else:

            if button.value() == 0:
                confirmed = True

            # 確認完成
            if confirmed == True:

                status = "confirmed"

                set_led("green")
                show_confirmed()
                set_buzzer(False)

            # 尚未確認
            else:

                status = "reminding"

                set_led("red")
                show_items()

                if reminded == False:
                    beep(3)
                    reminded = True

    # 感測器測量失敗
    else:

        status = "error"

        print("Measurement failed")

        set_led("off")
        set_buzzer(False)

        oled.fill(0)
        oled.text("Sensor Error", 0, 0)
        oled.show()

    print("Status:", status)

    # 建立 MQTT 資料
    data = {
        "distance_cm": distance,
        "status": status,
        "threshold_cm": threshold
    }

    # 轉換成 JSON 字串
    payload = json.dumps(data)

    print(payload)

    # 每兩秒發布一次 MQTT 資料
    if client is not None:

        if time.ticks_diff(time.ticks_ms(), last_publish) >= 2000:

            try:
                client.publish(TOPIC_PUB, payload.encode())
                print("MQTT Published:", payload)

            except Exception as e:
                print("Publish error:", e)
                client = None

            last_publish = time.ticks_ms()

    time.sleep(0.2)
