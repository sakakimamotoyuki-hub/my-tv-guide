// 1. 放送局リスト（東海・岐阜エリア）
const channels = [
  { id: "nhk_g", name: "NHK総合", ch: "011" },
  { id: "nhk_e", name: "NHKEテレ", ch: "021" },
  { id: "tokai", name: "東海テレビ", ch: "011" },
  { id: "chukyo", name: "中京テレビ", ch: "041" },
  { id: "cbc", name: "CBCテレビ", ch: "051" },
  { id: "nagoya", name: "メ〜テレ", ch: "061" },
  { id: "gifu", name: "ぎふチャン", ch: "081" },
  { id: "aichi", name: "テレビ愛知", ch: "101" }
];

// 2. ジャンル定義
const genreNames = {
  drama: "ドラマ",
  anime: "アニメ・特撮",
  variety: "バラエティ",
  news: "ニュース・報道",
  sports: "スポーツ",
  other: "情報・その他"
};

// 3. サンプル番組データ（20:00〜24:00）
// ※将来ここを外部JSONやFirebaseから読み込むように差し替えます
const samplePrograms = [
  // 中京テレビ
  {
    channelId: "chukyo",
    start: "20:00",
    duration: 60,
    title: "笑ってコラえて！SP",
    genre: "variety",
    desc: "日本全国の素敵な人に出会う旅！ダーツの旅スペシャルをお届けします。",
    cast: "所ジョージ、佐藤栞里 ほか"
  },
  {
    channelId: "chukyo",
    start: "21:00",
    duration: 54,
    title: "俺たちの箱根駅伝",
    genre: "drama",
    desc: "池井戸潤原作ドラマ化。箱根駅伝の中継を担うテレビ局の舞台裏を描く熱い物語。",
    cast: "大泉洋 ほか"
  },
  {
    channelId: "chukyo",
    start: "21:54",
    duration: 6,
    title: "天気予報",
    genre: "news",
    desc: "東海3県の明日の天気をお伝えします。",
    cast: "気象予報士"
  },
  {
    channelId: "chukyo",
    start: "22:00",
    duration: 60,
    title: "追跡取材 news LOG",
    genre: "news",
    desc: "最新のニュースと独自取材の特集を深掘り解説。",
    cast: "ニュースキャスター陣"
  },

  // CBCテレビ
  {
    channelId: "cbc",
    start: "20:00",
    duration: 54,
    title: "熱狂マニアさん！SP",
    genre: "variety",
    desc: "マニアが厳選する最強のお土産・グルメベスト10を発表！",
    cast: "ウエンツ瑛士、飯塚悟志 ほか"
  },
  {
    channelId: "cbc",
    start: "20:54",
    duration: 66,
    title: "いくらかわかる金？",
    genre: "variety",
    desc: "世の中の気になるお金事情を調査する検証バラエティ。",
    cast: "澤部佑、杉山真也 ほか"
  },
  {
    channelId: "cbc",
    start: "22:00",
    duration: 60,
    title: "情報7daysニュースキャスター",
    genre: "news",
    desc: "1週間の注目ニュースを独自の視点で総まとめ。",
    cast: "安住紳一郎、三谷幸喜 ほか"
  },

  // メ〜テレ
  {
    channelId: "nagoya",
    start: "20:00",
    duration: 84,
    title: "サタデーステーション",
    genre: "news",
    desc: "週末に知りたい注目のニュースやスポーツを詳しくお伝えします。",
    cast: "高島彩 ほか"
  },
  {
    channelId: "nagoya",
    start: "21:24",
    duration: 66,
    title: "あにいもうと（スペシャルドラマ）",
    genre: "drama",
    desc: "家族の絆と葛藤を描くヒューマンドラマ。",
    cast: "大泉洋、宮崎あおい ほか"
  },
  {
    channelId: "nagoya",
    start: "22:30",
    duration: 30,
    title: "深夜のアニメ枠",
    genre: "anime",
    desc: "話題の新作アニメーション第5話。主人公たちの新たな冒険が始まる。",
    cast: "声優A、声優B、声優C"
  },

  // テレビ愛知
  {
    channelId: "aichi",
    start: "20:00",
    duration: 60,
    title: "愛知の絶品グルメ旅",
    genre: "variety",
    desc: "地元民が愛する隠れた名店を巡るグルメ番組。",
    cast: "地元タレント ほか"
  },
  {
    channelId: "aichi",
    start: "21:00",
    duration: 60,
    title: "出没！アド街ック天国",
    genre: "other",
    desc: "街の魅力をベスト20形式で徹底紹介！",
    cast: "井ノ原快彦 ほか"
  },
  {
    channelId: "aichi",
    start: "22:00",
    duration: 30,
    title: "週末アニメ劇場",
    genre: "anime",
    desc: "人気コミック原作のアニメ最新話。",
    cast: "声優X、声優Y"
  },
  {
    channelId: "aichi",
    start: "22:30",
    duration: 30,
    title: "スポーツウォッチャー",
    genre: "sports",
    desc: "プロ野球・Jリーグなど今日の試合結果を速報！",
    cast: "スポーツキャスター"
  }
];

// 表示する時間帯の設定（例：20時〜24時）
const START_HOUR = 20;
const END_HOUR = 24;
const PIXELS_PER_MINUTE = 3; // 1分あたり3px（1時間 = 180px）

// 時間を「START_HOURからの経過分数」に変換する関数
function timeToMinutes(timeStr) {
  const [h, m] = timeStr.split(":").map(Number);
  return (h - START_HOUR) * 60 + m;
}

// 番組表を描画する関数
function renderEPG() {
  const grid = document.getElementById("epg-grid");
  grid.innerHTML = "";

  // 1. 左上の角セル
  const corner = document.createElement("div");
  corner.className = "corner-cell";
  grid.appendChild(corner);

  // 2. 放送局ヘッダー（横並び）
  channels.forEach(ch => {
    const header = document.createElement("div");
    header.className = "channel-header";
    header.innerHTML = `
      <span class="channel-ch">${ch.ch}</span>
      <span>${ch.name}</span>
    `;
    grid.appendChild(header);
  });

  // 3. 左端の時間軸列
  const timeCol = document.createElement("div");
  timeCol.className = "time-column";
  for (let h = START_HOUR; h < END_HOUR; h++) {
    const slot = document.createElement("div");
    slot.className = "time-slot";
    slot.style.height = `${60 * PIXELS_PER_MINUTE}px`;
    slot.textContent = `${h}:00`;
    timeCol.appendChild(slot);
  }
  grid.appendChild(timeCol);

  // 4. 各局の番組列と番組カード
  const totalHeight = (END_HOUR - START_HOUR) * 60 * PIXELS_PER_MINUTE;

  channels.forEach(ch => {
    const col = document.createElement("div");
    col.className = "channel-column";
    col.style.height = `${totalHeight}px`;

    // この局の番組を抽出
    const chPrograms = samplePrograms.filter(p => p.channelId === ch.id);

    chPrograms.forEach(prog => {
      const topPx = timeToMinutes(prog.start) * PIXELS_PER_MINUTE;
      const heightPx = prog.duration * PIXELS_PER_MINUTE;
      const minStr = prog.start.split(":")[1];

      const card = document.createElement("div");
      card.className = `program-card genre-${prog.genre}`;
      card.style.top = `${topPx}px`;
      card.style.height = `${heightPx}px`;

      card.innerHTML = `
        <div>
          <span class="prog-time">${minStr}</span>
          <span class="prog-title">${prog.title}</span>
        </div>
        ${prog.duration >= 30 ? `<div class="prog-desc">${prog.desc}</div>` : ""}
      `;

      // タップ時にモーダルを開く
      card.addEventListener("click", () => openModal(prog, ch.name));
      col.appendChild(card);
    });

    grid.appendChild(col);
  });
}

// モーダルを開く処理
function openModal(prog, channelName) {
  const modal = document.getElementById("program-modal");
  const genreBadge = document.getElementById("modal-genre");

  genreBadge.textContent = genreNames[prog.genre] || "その他";
  genreBadge.className = `genre-badge genre-${prog.genre}`;

  document.getElementById("modal-title").textContent = prog.title;
  document.getElementById("modal-time").textContent = `${channelName} / ${prog.start}〜（${prog.duration}分）`;
  document.getElementById("modal-desc").textContent = prog.desc;
  document.getElementById("modal-cast").textContent = prog.cast || "情報なし";

  modal.classList.remove("hidden");
}

// モーダルを閉じる処理
document.getElementById("close-modal").addEventListener("click", () => {
  document.getElementById("program-modal").classList.add("hidden");
});
document.getElementById("modal-backdrop").addEventListener("click", () => {
  document.getElementById("program-modal").classList.add("hidden");
});

// 初期表示
renderEPG();
