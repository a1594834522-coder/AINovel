# Quick Start: AI鑷姩灏忚鍒涗綔骞冲彴

## 鐜瑕佹眰

### 鍚庣瑕佹眰
- Python 3.11+
- Google Generative AI API瀵嗛挜
- SQLite3

### 鍓嶇瑕佹眰
- Node.js 18+
- npm鎴杫arn

## 瀹夎姝ラ

### 1. 鍏嬮殕椤圭洰
```bash
git clone <repository-url>
cd ainovel
```

### 2. 鍚庣璁剧疆
```bash
# 鍒涘缓铏氭嫙鐜
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 鎴?venv\Scripts\activate     # Windows

# 瀹夎渚濊禆
pip install -r backend/requirements.txt

# 璁剧疆鐜鍙橀噺
cp .env.example .env
# 缂栬緫.env鏂囦欢娣诲姞GEMINI_API_KEY
```

### 3. 鍓嶇璁剧疆
```bash
cd frontend
npm install
```

## 杩愯搴旂敤

### 鍚姩鍚庣鏈嶅姟鍣?```bash
cd backend
uvicorn src.main:app --reload --port 8000
```

### 鍚姩鍓嶇寮€鍙戞湇鍔″櫒
```bash
cd frontend
npm run dev
```

### 璁块棶搴旂敤
鎵撳紑娴忚鍣ㄨ闂? http://localhost:3000

## 蹇€熸祴璇?
### 娴嬭瘯鍒涗綔娴佺▼
1. 鍦ㄩ椤佃緭鍏ョ伒鎰熷垱鎰?2. 璁剧疆鐩爣绔犺妭鏁帮紙渚嬪10绔狅級
3. 鐐瑰嚮"鐢熸垚澶х翰"鎸夐挳
4. 鏌ョ湅鐢熸垚鐨勫皬璇村ぇ绾?5. 鐐瑰嚮"寮€濮嬪垱浣?閫愮珷鐢熸垚鍐呭

### 娴嬭瘯鍏ㄥ眬绾跨鐞?1. 鍦ㄥ垱浣滆繃绋嬩腑锛岀偣鍑?鍏ㄥ眬绾跨鐞?鏍囩
2. 鏌ョ湅褰撳墠鐨勪笘鐣岀嚎銆佷汉鐗╃嚎銆佹劅鎯呯嚎
3. 灏濊瘯淇敼浜虹墿鍏崇郴鎴栦笘鐣岃璁惧畾
4. 瑙傚療绯荤粺濡備綍鏍规嵁淇敼璋冩暣鍚庣画鍓ф儏

### 娴嬭瘯鐢ㄦ埛浜や簰
1. 鍦ㄤ换鎰忕珷鑺傛殏鍋滃垱浣?2. 鎵嬪姩淇敼绔犺妭鍐呭鎴栧叏灞€绾?3. 缁х画鍒涗綔瑙傚療鍙樺寲

## API娴嬭瘯

### 鐢熸垚澶х翰
```bash
curl -X POST http://localhost:8000/api/outline \
  -H "Content-Type: application/json" \
  -d '{
    "inspiration": "涓€涓叧浜庝汉宸ユ櫤鑳借幏寰楁儏鎰熺殑鏁呬簨",
    "chapters": 12,
    "genre": ["绉戝够", "鎯呮劅"]
  }'
```

### 鍒涗綔绔犺妭
```bash
curl -X POST http://localhost:8000/api/chapter \
  -H "Content-Type: application/json" \
  -d '{
    "novel_id": "123",
    "chapter_number": 1
  }'
```

### 鑾峰彇鍏ㄥ眬绾跨姸鎬?```bash
curl http://localhost:8000/api/global-lines/123
```

## 楠岃瘉妫€鏌ユ竻鍗?
鉁?**鍚庣鏈嶅姟杩愯姝ｅ父**
- [ ] API鏈嶅姟鍣ㄥ惎鍔ㄦ垚鍔?- [ ] 鏁版嵁搴撹繛鎺ユ甯?- [ ] Gemini API瀵嗛挜閰嶇疆姝ｇ‘

鉁?**鍓嶇鐣岄潰鍙敤**
- [ ] 寮€鍙戞湇鍔″櫒杩愯
- [ ] 椤甸潰鍔犺浇鏃犻敊璇?- [ ] 鍩烘湰浜や簰鍔熻兘姝ｅ父

鉁?**鏍稿績鍔熻兘娴嬭瘯**
- [ ] 鐏垫劅杈撳叆鍜屽ぇ绾茬敓鎴?- [ ] 绔犺妭鍒涗綔娴佺▼
- [ ] 鍏ㄥ眬绾挎煡鐪嬪拰淇敼
- [ ] 瀹炴椂鏇存柊鍝嶅簲

鉁?**鎬ц兘鍩哄噯**
- [ ] 澶х翰鐢熸垚鏃堕棿 < 60绉?- [ ] 绔犺妭鐢熸垚鏃堕棿 < 30绉?- [ ] 鍏ㄥ眬绾挎洿鏂?< 5绉?
## 鏁呴殰鎺掗櫎

### 甯歌闂

**Q: Gemini API璋冪敤澶辫触**
A: 妫€鏌PI瀵嗛挜鏄惁姝ｇ‘璁剧疆锛岄厤棰濇槸鍚﹀厖瓒?
**Q: 鏁版嵁搴撹繛鎺ラ敊璇?*
A: 纭繚SQLite鏂囦欢鏈夊啓鍏ユ潈闄?
**Q: 鍓嶇鏃犳硶杩炴帴鍚庣**
A: 妫€鏌ORS閰嶇疆鍜屽悗绔鍙?
**Q: 鍒涗綔杩囩▼涓柇**
A: 妫€鏌ョ綉缁滆繛鎺ュ拰API鍝嶅簲鏃堕棿

### 鏃ュ織鏌ョ湅

鍚庣鏃ュ織:
```bash
tail -f backend/logs/app.log
```

鍓嶇鏃ュ織:
- 娴忚鍣ㄥ紑鍙戣€呭伐鍏?鈫?Console鏍囩
- 鏌ョ湅缃戠粶璇锋眰鍜岄敊璇俊鎭?
## 涓嬩竴姝?
瀹屾垚蹇€熸祴璇曞悗锛屽彲浠?
1. 鎺㈢储楂樼骇鍔熻兘锛堥鏍艰皟鏁淬€佹壒閲忔搷浣滅瓑锛?2. 鏌ョ湅绯荤粺鐢熸垚鐨勮拷韪暟鎹?3. 娴嬭瘯闀跨瘒灏忚鍒涗綔鎬ц兘
4. 楠岃瘉杈撳嚭鏍煎紡鍏煎鎬
