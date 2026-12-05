import json
import re
from datetime import datetime, timezone, timedelta
import urllib.request
from bs4 import BeautifulSoup

JST = timezone(timedelta(hours=9))
now = datetime.now(JST)
if now.hour < 5:
    target_date = now - timedelta(days=1)
else:
    target_date = now

date_str = target_date.strftime("%Y%m%d")
display_date = target_date.strftime("%m/%d(%a)").replace("Mon","月").replace("Tue","火").replace("Wed","水").replace("Thu","木").replace("Fri","金").replace("Sat","土").replace("Sun","日")

CHANNEL_MAP = {
    "NHK総合": "nhk_g",
    "NHKEテレ": "nhk_e",
    "東海テレビ": "tokai",
    "中京テレビ": "chukyo",
    "CBC": "cbc",
    "メ〜テレ": "nagoya",
    "ぎふチャン": "gifu",
    "テレビ愛知": "aichi"
}

def detect_genre(title, desc, raw_genre=""):
    text = f"{title} {desc} {raw_genre}"
    if any(k in text for k in ["アニメ", "プリキュア", "ワンピース", "コナン", "ドラえもん", "ちいかわ", "仮面ライダー", "戦隊"]):
        return "anime"
    if any(k in text for k in ["野球", "サッカー", "ゴルフ", "テニス", "相撲", "スポーツ", "駅伝", "マラソン", "オリンピック", "W杯", "試合", "中継"]):
        return "sports"
    if any(k in text for k in ["ドラマ", "連続テレビ小説", "大河", "劇場", "ミステリー", "サスペンス", "金曜ロード", "土曜プレミアム"]):
        return "drama"
    if any(k in text for k in ["ニュース", "報道", "天気", "Nスタ", "zero", "ステーション", "WBS", "モーニングショー"]):
        return "news"
    if any(k in text for k in ["バラエティ", "SP", "笑って", "マツコ", "アメトーーク", "ロンドンハーツ", "水曜日のダウンタウン", "イッテQ", "モニタリング"]):
        return "variety"
    return "other"

def fetch_programs():
    url = f"https://tvkingdom.jp{date_str}0500&span=24"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    programs = []

    try:
        with urllib.request.urlopen(req, timeout=20) as res:
            html = res.read().decode("utf-8", errors="ignore")
        soup = BeautifulSoup(html, "html.parser")

        station_headers = [th.get_text(strip=True) for th in soup.select(".chartStation")]
        columns = soup.select(".chartColumn")

        for idx, col in enumerate(columns):
            st_name = station_headers[idx] if idx < len(station_headers) else ""
            ch_id = None
            for key, val in CHANNEL_MAP.items():
                if key in st_name:
                    ch_id = val
                    break
            if not ch_id:
                continue

            items = col.select(".cellSchedule")
            for item in items:
                time_el = item.select_one(".time")
                title_el = item.select_one(".scheduleTitle")
                desc_el = item.select_one(".scheduleSummary")

                if not time_el or not title_el:
                    continue

                start_time = time_el.get_text(strip=True)
                title = title_el.get_text(strip=True)
                full_text = desc_el.get_text(" ", strip=True) if desc_el else ""

                cast = ""
                desc = full_text
                cast_match = re.search(r"(【出演】|【声】|出演：|キャスト：)(.+)", full_text)
                if cast_match:
                    cast = cast_match.group(2).strip()
                    desc = full_text[:cast_match.start()].strip()

                duration = 30
                style = item.get("style", "")
                h_match = re.search(r"height:\s*(\d+)px", style)
                if h_match:
                    px = int(h_match.group(1))
                    duration = max(5, round(px / 2))

                genre = detect_genre(title, desc)

                programs.append({
                    "channelId": ch_id,
                    "start": start_time,
                    "duration": duration,
                    "title": title,
                    "genre": genre,
                    "desc": desc,
                    "cast": cast
                })
    except Exception as e:
        print("Fetch error:", e)

    output = {
        "date": f"今日 {display_date}",
        "updatedAt": now.strftime("%H:%M"),
        "programs": programs
    }

    with open("programs.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    fetch_programs()
