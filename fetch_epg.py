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
iso_date = target_date.strftime("%Y-%m-%d")
display_date = target_date.strftime("%m/%d(%a)").replace("Mon","月").replace("Tue","火").replace("Wed","水").replace("Thu","木").replace("Fri","金").replace("Sat","土").replace("Sun","日")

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

def detect_genre(title, desc="", genre_code=""):
    text = f"{title} {desc}"
    if genre_code.startswith("07") or any(k in text for k in ["アニメ", "プリキュア", "ワンピース", "コナン", "ドラえもん", "ちいかわ", "仮面ライダー", "戦隊", "おさるのジョージ", "トーマス", "おしりたんてい"]):
        return "anime"
    if genre_code.startswith("01") or any(k in text for k in ["野球", "サッカー", "ゴルフ", "テニス", "相撲", "スポーツ", "駅伝", "マラソン", "オリンピック", "W杯", "試合", "中継", "SPORTS"]):
        return "sports"
    if genre_code.startswith("03") or any(k in text for k in ["ドラマ", "連続テレビ小説", "大河", "劇場", "ミステリー", "サスペンス", "金曜ロード", "土曜プレミアム", "土ドラ", "夜ドラ"]):
        return "drama"
    if genre_code.startswith("00") or any(k in text for k in ["ニュース", "報道", "天気", "Nスタ", "zero", "ステーション", "WBS", "モーニングショー", "News", "おはよう日本", "気象情報"]):
        return "news"
    if genre_code.startswith("05") or any(k in text for k in ["バラエティ", "SP", "笑って", "マツコ", "アメトーーク", "ロンドンハーツ", "水曜日のダウンタウン", "イッテQ", "モニタリング", "さんま", "チコちゃん", "カネオくん"]):
        return "variety"
    return "other"

def fetch_nhk_official(programs):
    # NHK公式番組表JSON（岐阜放送局エリア: 210）
    services = [("g1", "nhk_g"), ("e1", "nhk_e")]
    next_iso = (target_date + timedelta(days=1)).strftime("%Y-%m-%d")

    for srv, ch_id in services:
        for d_iso, is_next in [(iso_date, False), (next_iso, True)]:
            url = f"https://nhk.or.jp{srv}/{d_iso}.json?key=dummy"
            # 公開フィードURL（認証不要のNHK番組表データ）
            pub_url = f"https://nhk.jp{srv}/{d_iso}.json"
            for u in [pub_url, url]:
                try:
                    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(req, timeout=15) as res:
                        data = json.loads(res.read().decode("utf-8"))
                    items = data.get("list", {}).get(srv, [])
                    for item in items:
                        st = item.get("start_time", "")
                        et = item.get("end_time", "")
                        if not st or not et:
                            continue
                        dt_s = datetime.fromisoformat(st)
                        dt_e = datetime.fromisoformat(et)
                        if not is_next and dt_s.hour < 5:
                            continue
                        if is_next and dt_s.hour >= 5:
                            continue
                        dur = max(5, int((dt_e - dt_s).total_seconds() // 60))
                        g_codes = item.get("genres", [])
                        g_code = g_codes[0] if g_codes else ""
                        programs.append({
                            "channelId": ch_id,
                            "start": dt_s.strftime("%H:%M"),
                            "duration": dur,
                            "title": item.get("title", ""),
                            "genre": detect_genre(item.get("title", ""), item.get("subtitle", ""), g_code),
                            "desc": item.get("subtitle", ""),
                            "cast": item.get("act", "")
                        })
                    if items:
                        break
                except Exception:
                    continue

def fetch_all_stations_fallback(programs):
    # Yahoo!テレビ / 番組表公開HTMLからの取得（岐阜エリア: area=21）
    urls = [
        f"https://yahoo.co.jp{date_str}&s=1&va=24&vb=1&vc=0&vd=0&ve=1",
        f"https://tvkingdom.jp"
    ]
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "ja,en-US;q=0.7,en;q=0.3"
            })
            with urllib.request.urlopen(req, timeout=20) as res:
                html = res.read().decode("utf-8", errors="ignore")
            soup = BeautifulSoup(html, "html.parser")

            # Yahoo!テレビ形式の解析
            for li in soup.select("li, tr, div.program"):
                txt = li.get_text(" ", strip=True)
                time_m = re.search(r"(\d{1,2}:\d{2})\s*[〜～\-]\s*(\d{1,2}:\d{2})", txt)
                if not time_m:
                    continue
                ch_id = None
                for k, v in CHANNEL_MAP.items():
                    if k in txt:
                        ch_id = v
                        break
                if not ch_id:
                    continue
                sh, sm = map(int, time_m.group(1).split(":"))
                eh, em = map(int, time_m.group(2).split(":"))
                dur = (eh * 60 + em) - (sh * 60 + sm)
                if dur <= 0:
                    dur += 24 * 60
                title_el = li.select_one("a, h3, h4, .title")
                title = title_el.get_text(strip=True) if title_el else txt[:30]
                programs.append({
                    "channelId": ch_id,
                    "start": f"{sh:02d}:{sm:02d}",
                    "duration": max(5, dur),
                    "title": title,
                    "genre": detect_genre(title, txt),
                    "desc": txt,
                    "cast": ""
                })
        except Exception:
            continue

def main():
    programs = []
    fetch_nhk_official(programs)
    fetch_all_stations_fallback(programs)

    output = {
        "date": f"今日 {display_date}",
        "updatedAt": now.strftime("%H:%M"),
        "programs": programs
    }
    with open("programs.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print("Total programs:", len(programs))

if __name__ == "__main__":
    main()
