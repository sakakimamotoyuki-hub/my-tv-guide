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

# 岐阜エリア（ggm_group_id=64）の放送局マッピング
CHANNEL_MAP = {
    "NHK総合": "nhk_g",
    "NHKEテレ": "nhk_e",
    "Eテレ": "nhk_e",
    "東海テレビ": "tokai",
    "中京テレビ": "chukyo",
    "CBC": "cbc",
    "メ〜テレ": "nagoya",
    "メ～テレ": "nagoya",
    "ぎふチャン": "gifu",
    "テレビ愛知": "aichi"
}

def detect_genre(title, desc, raw_genre=""):
    text = f"{title} {desc} {raw_genre}"
    if any(k in text for k in ["アニメ", "プリキュア", "ワンピース", "コナン", "ドラえもん", "ちいかわ", "仮面ライダー", "戦隊", "おさるのジョージ", "トーマス", "スポンジ・ボブ", "おしりたんてい", "クックルン"]):
        return "anime"
    if any(k in text for k in ["野球", "サッカー", "ゴルフ", "テニス", "相撲", "スポーツ", "駅伝", "マラソン", "オリンピック", "W杯", "試合", "中継", "SPORTS", "ドラHOT", "うまんちゅ"]):
        return "sports"
    if any(k in text for k in ["ドラマ", "連続テレビ小説", "大河", "劇場", "ミステリー", "サスペンス", "金曜ロード", "土曜プレミアム", "土ドラ", "夜ドラ"]):
        return "drama"
    if any(k in text for k in ["ニュース", "報道", "天気", "Nスタ", "zero", "ステーション", "WBS", "モーニングショー", "News", "おはよう日本", "気象情報"]):
        return "news"
    if any(k in text for k in ["バラエティ", "SP", "笑って", "マツコ", "アメトーーク", "ロンドンハーツ", "水曜日のダウンタウン", "イッテQ", "モニタリング", "さんま", "めちゃイケ", "チコちゃん", "カネオくん", "家族に乾杯"]):
        return "variety"
    return "other"

def parse_duration_and_start(time_text, default_start="05:00"):
    # "08:00-09:30" や "8:00〜9:30" 形式から開始時刻と分数(duration)を計算
    m = re.search(r"(\d{1,2}):(\d{2})\s*[-〜～]\s*(\d{1,2}):(\d{2})", time_text)
    if m:
        sh, sm, eh, em = map(int, m.groups())
        start_str = f"{sh:02d}:{sm:02d}"
        start_min = sh * 60 + sm
        end_min = eh * 60 + em
        if end_min <= start_min:
            end_min += 24 * 60
        return start_str, max(5, end_min - start_min)
    return default_start, 30

def fetch_programs():
    url = f"https://bangumi.org{date_str}"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
            "Accept-Language": "ja,en-US;q=0.9,en;q=0.8"
        }
    )
    programs = []

    try:
        with urllib.request.urlopen(req, timeout=25) as res:
            html = res.read().decode("utf-8", errors="ignore")
        soup = BeautifulSoup(html, "html.parser")

        # 放送局リスト取得
        station_names = []
        for el in soup.select(".station_name, .ch_name, th[data-station], [class*='station']"):
            txt = el.get_text(strip=True)
            if any(k in txt for k in CHANNEL_MAP.keys()):
                station_names.append(txt)

        # 番組表の列（局ごとのコンテナ）を取得
        columns = soup.select(".program_line, .epg_col, ul.program_list, [class*='program_col']")
        if not columns:
            # フォールバック：局の親要素から探索
            columns = [col for col in soup.find_all(["ul", "div", "td"]) if len(col.find_all("a", href=re.compile(r"/tv_events/"))) >= 5]

        # 重複する親コンテナを除外し、末端の局列のみ抽出
        filtered_cols = []
        for col in columns:
            if not any(col in other.descendants for other in columns if other != col):
                filtered_cols.append(col)

        for idx, col in enumerate(filtered_cols):
            # 局名の特定
            col_header_text = station_names[idx] if idx < len(station_names) else ""
            if not col_header_text:
                parent_txt = col.parent.get_text(" ", strip=True)[:40] if col.parent else ""
                col_header_text = parent_txt

            ch_id = None
            for key, val in CHANNEL_MAP.items():
                if key in col_header_text:
                    ch_id = val
                    break
            if not ch_id:
                continue

            current_hour = 5
            links = col.find_all("a", href=re.compile(r"/tv_events/"))
            for a_tag in links:
                card = a_tag.parent if a_tag.parent and a_tag.parent.name in ["li", "div"] else a_tag
                raw_text = card.get_text("\n", strip=True)
                lines = [line.strip() for line in raw_text.split("\n") if line.strip()]
                if not lines:
                    continue

                # 分表記（例: "00", "30", "45"）の抽出
                start_str = None
                title = ""
                desc = ""

                # 時間範囲が含まれる場合
                time_range_match = re.search(r"\d{1,2}:\d{2}\s*[-〜～]\s*\d{1,2}:\d{2}", raw_text)
                if time_range_match:
                    start_str, duration = parse_duration_and_start(time_range_match.group(0))
                else:
                    # 2桁の分表記（先頭行が数字2桁の場合）
                    if re.fullmatch(r"\d{1,2}", lines[0]):
                        minute = int(lines[0])
                        start_str = f"{current_hour % 24:02d}:{minute:02d}"
                        if minute >= 45:
                            current_hour += 1
                        lines = lines[1:]
                    else:
                        start_str = f"{current_hour % 24:02d}:00"
                    duration = 30

                # "見逃し" などのバッジを除去してタイトル・概要を抽出
                clean_lines = [l for l in lines if l not in ["見逃し", "新", "終", "再", "字", "デ"]]
                if not clean_lines:
                    continue

                title = clean_lines[0]
                desc = " ".join(clean_lines[1:]) if len(clean_lines) > 1 else ""

                # 出演者情報の抽出
                cast = ""
                cast_match = re.search(r"(【出演】|【声】|【キャスター】|【指導】|出演[：:\s]|ゲスト[：:\s])(.+)", desc)
                if cast_match:
                    cast = cast_match.group(2).strip()

                # style属性から高さ(px)が取れる場合は放送時間を精密計算（1時間=120px〜180px想定）
                style_str = card.get("style", "")
                h_match = re.search(r"height\s*:\s*(\d+(?:\.\d+)?)px", style_str)
                if h_match and not time_range_match:
                    px = float(h_match.group(1))
                    if px >= 10:
                        duration = max(5, round(px / 2.5))

                genre = detect_genre(title, desc)

                programs.append({
                    "channelId": ch_id,
                    "start": start_str,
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
    print(f"Saved {len(programs)} programs.")

if __name__ == "__main__":
    fetch_programs()
