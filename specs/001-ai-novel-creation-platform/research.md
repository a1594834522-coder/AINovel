**重要说明（2025-09-13）**：当前项目未集成 LangGraph；文档中提及 LangGraph 的内容为后续规划，不影响当前实现。

# Research Findings: AI鑷姩灏忚鍒涗綔骞冲彴

## 鎶€鏈€夊瀷鐮旂┒

### 鍓嶇妗嗘灦閫夋嫨: React + Vite
**Decision**: 浣跨敤React 18 + Vite
**Rationale**: 
- React缁勪欢鍖栨灦鏋勯€傚悎澶嶆潅鐨勫皬璇村垱浣滅晫闈?- Vite鎻愪緵蹇€熺殑寮€鍙戞湇鍔″櫒鍜屾瀯寤烘€ц兘
- 涓板瘜鐨勭敓鎬佺郴缁熷拰绀惧尯鏀寔
**Alternatives considered**: 
- Vue 3: 鍚屾牱浼樼浣哛eact鍦ㄥ鏉傜姸鎬佺鐞嗘柟闈㈡洿鎴愮啛
- Svelte: 缂栬瘧鏃朵紭鍖栦絾鐢熸€佺郴缁熺浉瀵硅緝灏?
### 鍚庣妗嗘灦閫夋嫨: LangGraph + FastAPI
**Decision**: LangGraph澶勭悊鍒涗綔娴佺▼锛孎astAPI鎻愪緵REST API
**Rationale**:
- LangGraph涓撻棬涓烘湁鐘舵€併€佸惊鐜殑AI宸ヤ綔娴佽璁?- FastAPI鎻愪緵绫诲瀷瀹夊叏鐨凙PI鍜岃嚜鍔ㄦ枃妗?- 涓よ€呯粨鍚堟彁渚涙竻鏅扮殑鏋舵瀯鍒嗙
**Alternatives considered**:
- 绾疐astAPI: 缂哄皯LangGraph鐨勭姸鎬佺鐞嗗拰寰幆鏀寔
- Django: 杩囦簬閲嶉噺绾э紝涓嶉€傚悎AI宸ヤ綔娴?
### 鏁版嵁搴撻€夋嫨: SQLite
**Decision**: 浣跨敤SQLite浣滀负鎸佷箙鍖栧瓨鍌?**Rationale**:
- 杞婚噺绾э紝閫傚悎鍗曠敤鎴峰簲鐢?- 鏀寔瀹屾暣鐨凷QL鍔熻兘
- 鏃犻渶鍗曠嫭鐨勬暟鎹簱鏈嶅姟鍣?**Alternatives considered**:
- PostgreSQL: 鍔熻兘寮哄ぇ浣嗚繃搴﹀鏉?- JSON鏂囦欢: 绠€鍗曚絾缂哄皯鏌ヨ鑳藉姏鍜屼簨鍔℃敮鎸?
### AI妯″瀷閫夋嫨: Gemini 2.5 Flash
**Decision**: 浣跨敤Google Gemini 2.5 Flash妯″瀷
**Rationale**:
- 涓撲负鍒涗綔浠诲姟浼樺寲
- 鏀寔闀夸笂涓嬫枃绐楀彛
- 鎬т环姣旈珮
**Alternatives considered**:
- GPT-4: 鎬ц兘浼樼浣嗘垚鏈緝楂?- Claude 3: 鍚屾牱浼樼浣咥PI鍙敤鎬ц€冭檻

## 鏋舵瀯妯″紡鐮旂┒

### 鐘舵€佺鐞嗘ā寮?**Decision**: LangGraph鏄惧紡鐘舵€佺鐞?**Rationale**:
- 涓哄皬璇村垱浣滄彁渚涙竻鏅扮殑鐘舵€佹紨鍖栬窡韪?- 鏀寔妫€鏌ョ偣鍜屾寔涔呭寲
- 澶╃劧鏀寔寰幆鍜岃凯浠?
### API璋冪敤浼樺寲绛栫暐
**Decision**: 鎵归噺澶勭悊 + 鏈湴缂撳瓨 + 鏉′欢鎵ц
**Rationale**:
- 鍑忓皯Gemini API璋冪敤娆℃暟
- 鍒╃敤鏈湴鐘舵€侀伩鍏嶉噸澶嶆煡璇?- 鍙湪蹇呰鏃惰皟鐢ㄦ槀璐垫搷浣?
## 瑙ｅ喅NEEDS CLARIFICATION

### 鐢ㄦ埛浜や簰鏂瑰紡
**Decision**: Web鐣岄潰鎻愪緵鍙鍖栧叏灞€绾跨紪杈戝櫒
**Rationale**:
- 鐩磋鐨勫浘褰㈢晫闈㈡渶閫傚悎鍒涙剰宸ヤ綔
- 鏀寔瀹炴椂棰勮淇敼鏁堟灉
- 绗﹀悎鐜颁唬UX鏍囧噯

### 鍏ㄥ眬绾挎洿鏂版満鍒?**Decision**: 鐢ㄦ埛涓诲姩瑙﹀彂 + 鑷姩鍐茬獊妫€娴?**Rationale**:
- 缁欎簣鐢ㄦ埛瀹屽叏鐨勬帶鍒舵潈
- 绯荤粺鎻愪緵鏅鸿兘鍐茬獊妫€娴嬪拰寤鸿
- 骞宠　鑷姩鍖栦笌鐢ㄦ埛鎺у埗

### 杈撳嚭鏍煎紡
**Decision**: 鏍囧噯Markdown鏍煎紡 + 鍒嗙珷鑺傛枃浠?**Rationale**:
- Markdown鍏煎鐣寗灏忚骞冲彴
- 鍒嗘枃浠朵究浜庣鐞嗗拰鐗堟湰鎺у埗
- 鏀寔鍚庣画鏍煎紡杞崲

### 瑙勬ā闄愬埗
**Decision**: 鍔ㄦ€佸鐞嗭紝鏃犵‖鎬ч檺鍒?**Rationale**:
- 鏍规嵁鐢ㄦ埛纭欢鍜孉PI闄愬埗鍔ㄦ€佽皟鏁?- 鎻愪緵杩涘害淇濆瓨鍜岀户缁姛鑳?- 浼樺寲绠楁硶澶勭悊闀挎枃鏈?
### 鏂囧姘村钩鏈熸湜
**Decision**: 鍟嗕笟鍑虹増绾ц川閲忔爣鍑?**Rationale**:
- 鐩爣鍙戝竷鍒扮暘鑼勫皬璇村钩鍙?- 闇€瑕佺鍚堢綉缁滄枃瀛︽爣鍑?- 鎻愪緵椋庢牸璋冩暣閫夐」
