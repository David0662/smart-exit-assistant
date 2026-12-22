# 智慧出門提醒助手（Smart Exit Assistant）
## 1. 專題名稱與一句話說明
利用 ESP32 與超音波感測器偵測是否有使用者靠近，
使用 LED、蜂鳴器及 OLED 螢幕提醒使用者攜帶出門物品，
並使用 MQTT 傳輸資料至 Python 與 Node-RED。
## 2. 解決的情境（使用者故事）
平常我出門上課時，常匆匆忙忙的而忘記攜帶鑰匙、錢包、學生證或雨傘。
因此，我設計了一個智慧出門提醒助手。
當我靠近感測器 30 公分以內時，
系統會亮起紅燈、發出提示音，並顯示物品清單。
確認物品後按下按鈕，系統會亮起綠燈。
離開感測範圍後，系統恢復待機狀態。

## 3. 硬體清單與接線表

### 硬體清單

| 材料 | 數量 | 用途 |
|---|---:|---|
| ESP32 | 1 | 主控制器 |
| HC-SR04 超音波感測器 | 1 | 測量距離 |
| RGB LED | 1 | 顯示系統狀態 |
| 蜂鳴器 | 1 | 發出提醒聲音 |
| SSD1306 OLED | 1 | 顯示笑臉及物品清單 |
| 按鈕 | 1 | 確認物品 |
| 220Ω 電阻 | 3 | LED 限流 |
| 分壓電阻 | 2 | 降低 ECHO 訊號電壓 |
| 麵包板 | 1 | 電路連接 |
| 杜邦線 | 數條 | 元件接線 |
| USB 傳輸線 | 1 | 供電與程式傳輸 |

## GPIO 接線表

| 元件 | 接腳 | ESP32 腳位 | 工作電壓 | 備註 |
| --- | --- | --- | --- | --- |
| HC-SR04 | TRIG | GPIO 18 | 3.3V 訊號 | 觸發超音波 |
| HC-SR04 | ECHO | GPIO 19 | 分壓後約 3.23V | 分壓保護 |
| HC-SR04 | VCC | VIN / 5V | 5V | 供電 |
| RGB LED | R | GPIO 25 | 3.3V | 串聯 220Ω 電阻 |
| RGB LED | G | GPIO 26 | 3.3V | 串聯 220Ω 電阻 |
| RGB LED | B | GPIO 27 | 3.3V | 串聯 220Ω 電阻 |
| 蜂鳴器 | I/O | GPIO 23 | 3.3V | 低電位觸發（Active-Low） |
| 蜂鳴器 | VCC | 3V3 | 3.3V | 供電 |
| OLED | SDA | GPIO 21 | 3.3V | I2C 資料線 |
| OLED | SCL | GPIO 22 | 3.3V | I2C 時脈線 |
| OLED | VCC | 3V3 | 3.3V | 供電 |
| 按鈕 | 訊號 | GPIO 32 | 0～3.3V | 內部上拉，按下為 0 |
| 所有元件 | GND／共陰極 | GND | 0V | 共地 |

## 4. 系統架構圖與裝置爆炸圖

### 系統架構圖

![系統架構圖](images/system_design.png)

### 裝置爆炸圖
![裝置爆炸圖](images/smart_exit_wiring.png)

以上圖片由 AI 輔助生成。


## 5. MQTT Topic 規劃表與 QoS 說明

- MQTT Broker：mqtt.clearsky.idv.tw
- Port：1883
- QoS：0

| Topic | 發布端 | 訂閱端 | 用途 |
|---|---|---|---|
| D1546911/aita/esp32/exit | ESP32 | Python、Node-RED | 傳送距離與系統狀態 |

QoS 0 不保證每筆訊息都能成功送達，
但傳輸負擔較低，適合本專題的即時距離監測。

JSON 資料格式範例：

```json
{
    "threshold_cm": 30,
    "distance_cm": 25.36,
    "status": "reminding"
}
```

## 6. 安裝與執行步驟

### ESP32

1. 使用 USB 傳輸線連接 ESP32。
2. 開啟 Thonny 並選擇 MicroPython ESP32。
3. 確認已安裝 ssd1306 與 umqtt.simple。
4. 參考 secrets_example.py 建立 secrets.py。
5. 填入 Wi-Fi 與 MQTT 帳號密碼。
6. 將 esp32/main.py 與 secrets.py 上傳至 ESP32。
7. 執行 main.py。

### Python

在 VS Code 的終端機輸入：

```bash
uv sync
uv run python main.py
```

輸入 MQTT 密碼後，即可查看即時距離、
歷史紀錄、統計平均距離及儲存 JSON 紀錄。

### Node-RED

1. 安裝 Node-RED 與 node-red-dashboard。
2. 在終端機輸入：

```bash
node-red
```

3. 開啟 http://localhost:1880。
4. 匯入 node-red/flow.json。
5. 設定 MQTT 帳號與密碼。
6. 點擊 Deploy。
7. 開啟 http://localhost:1880/ui。

即可查看即時距離儀表與距離趨勢折線圖。

## 7. 已知問題與未來工作

### 已知問題

- ESP32 偶爾出現 Wi-Fi 連線不穩定的情況。
- 蜂鳴器發聲期間可能延遲按鈕偵測。
- 無法自動辨識使用者是否真的攜帶物品。
- MQTT 斷線後尚未實作自動重新連線機制。

### 未來工作

- 改善 Wi-Fi 與 MQTT 連線穩定性。
- 改善按鈕與蜂鳴器的反應速度。
- 增加自訂提醒物品的功能。

## 8. 參考資料與 AI 使用聲明

### 參考資料

- 老師 W01～W12 課堂講義。
- ESP32 與 MQTT 課堂講義。
- MicroPython 官方文件：https://docs.micropython.org/
- Node-RED 官方文件：https://nodered.org/docs/

### AI 使用聲明

本專題使用 ChatGPT 協助專題規劃、部分程式碼撰寫、
程式邏輯解釋、錯誤排除及系統架構圖與裝置爆炸圖製作。

本人負責硬體接線、程式操作與修改、功能整合、
MQTT 連線、Node-RED 設定及實機測試，並學習與理解專題使用的程式碼。

