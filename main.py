
import paho.mqtt.client as mqtt
import json
import time
from getpass import getpass
from utils import average_distance, save_records, load_records


# MQTT 連線設定
MQTT_BROKER = "mqtt.clearsky.idv.tw"
MQTT_PORT = 1883
MQTT_USER = "aita"

TOPIC = "D1546911/aita/esp32/exit"

# 歷史紀錄
records = []


def on_connect(client, userdata, flags, reason_code, properties):
    """確認 MQTT 連線結果，成功後訂閱主題。"""

    if reason_code == 0:
        print("MQTT connected")
        client.subscribe(TOPIC)
    else:
        print("Connection failed:", reason_code)


def on_message(client, userdata, msg):
    """接收 MQTT 資料並儲存至歷史紀錄。"""

    try:
        data = json.loads(msg.payload.decode())

        if not isinstance(data, dict):
            print("資料格式錯誤")
            return

        if "distance_cm" not in data or "status" not in data:
            print("資料欄位不完整")
            return

        distance = data["distance_cm"]

        if distance is not None:
            if not isinstance(distance, (int, float)):
                print("距離格式錯誤")
                return

        records.append(data)

    except (ValueError, UnicodeError) as e:
        print("資料解析錯誤：", e)


def show_menu():
    """顯示智慧出門提醒助手的操作選單。"""

    print("=" * 32)
    print("智慧出門提醒助手")
    print("=" * 32)
    print("1. 查看即時距離與狀態")
    print("2. 查看歷史紀錄")
    print("3. 統計平均距離")
    print("4. 儲存 JSON 紀錄")
    print("5. 離開程式")
    print("=" * 32)


def show_latest():
    """顯示最新的距離與狀態。"""

    if len(records) == 0:
        print("目前沒有距離資料")
        return

    data = records[-1]

    distance = data["distance_cm"]
    status = data["status"]

    if distance is not None:
        print(f"Distance: {distance:.2f} cm")
    else:
        print("Distance: Measurement failed")

    print(f"Status: {status}")


def show_history():
    """逐筆顯示歷史距離與狀態紀錄。"""

    if len(records) == 0:
        print("目前沒有歷史紀錄")
        return

    for i in range(len(records)):
        data = records[i]
        distance = data["distance_cm"]
        status = data["status"]

        if distance is not None:
            print(f"{i+1}. {distance:.2f} cm, {status}")
        else:
            print(f"{i+1}. Measurement failed, {status}")


def connect_with_retry(client, attempts):
    """使用遞迴方式重新嘗試 MQTT 網路連線。"""

    if attempts <= 0:
        print("已達最大嘗試次數")
        return False

    try:
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        return True

    except OSError as e:
        print("連線錯誤：", e)

        if attempts > 1:
            print("2 秒後重新嘗試連線")
            time.sleep(2)

        return connect_with_retry(client, attempts - 1)


def run_menu():
    """執行 CLI 選單並檢查使用者輸入。"""

    while True:
        show_menu()
        choice = input("請輸入選項：").strip()

        if choice == "1":
            show_latest()

        elif choice == "2":
            show_history()

        elif choice == "3":
            average = average_distance(records.copy())

            if average is None:
                print("目前沒有有效距離資料")
            else:
                print(f"平均距離：{average:.2f} cm")

        elif choice == "4":
            save_records(records.copy())

        elif choice == "5":
            print("程式結束")
            break

        else:
            print("輸入錯誤，請輸入 1～5")


def main():
    """啟動 MQTT 連線與 CLI 主程式。"""

    global records

    MQTT_PASS = getpass("請輸入 MQTT 密碼：")

    records = load_records()

    # 建立 MQTT 客戶端
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

    # 設定帳號與密碼
    client.username_pw_set(MQTT_USER, MQTT_PASS)

    # 設定回呼函式
    client.on_connect = on_connect
    client.on_message = on_message

    # 嘗試連線
    if connect_with_retry(client, 3):
        client.loop_start()

        try:
            run_menu()

        except KeyboardInterrupt:
            print("\n使用者停止程式")

        finally:
            client.disconnect()
            client.loop_stop()

    else:
        print("無法建立 MQTT 網路連線")


if __name__ == "__main__":
    main()
