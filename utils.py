
import json


def average_distance(records):
    """計算有效距離資料的平均值。"""

    total = 0
    count = 0

    for data in records:
        distance = data["distance_cm"]

        if distance is not None:
            total += distance
            count += 1

    if count == 0:
        return None

    return total / count


def save_records(records):
    """將歷史紀錄儲存至 JSON 檔案。"""

    try:
        with open("history.json", "w", encoding="utf-8") as file:
            json.dump(records, file, ensure_ascii=False, indent=4)

        print("歷史紀錄儲存成功")
        return True

    except OSError as e:
        print("儲存失敗：", e)
        return False


def load_records():
    """讀取 JSON 檔案中的歷史紀錄。"""

    try:
        with open("history.json", "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            print("歷史紀錄格式錯誤")
            return []

        print(f"成功載入 {len(data)} 筆歷史紀錄")
        return data

    except FileNotFoundError:
        print("尚未建立歷史紀錄檔案")
        return []

    except (OSError, ValueError) as e:
        print("讀取失敗：", e)
        return []
