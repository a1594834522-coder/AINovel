# Tasks: AI鑷姩灏忚鍒涗綔骞冲彴

**Input**: Design documents from `/specs/001-ai-novel-creation-platform/`
**Prerequisites**: plan.md, research.md, data-model.md, contracts/, quickstart.md

## Execution Flow (main)\n> 重要说明：当前仓库未集成 LangGraph；下文中与 LangGraph 相关的任务均为“可选/延后”，不影响现有 FastAPI 实现与测试。
```
1. 鍔犺浇鎶€鏈爤: React+Vite鍓嶇, LangGraph+FastAPI鍚庣, SQLite鏁版嵁搴?2. 浠庢暟鎹ā鍨嬫彁鍙?涓牳蹇冨疄浣?3. 浠嶢PI鍚堢害鐢熸垚4涓富瑕佺鐐规祴璇?4. 浠庣敤鎴锋晠浜嬬敓鎴?涓泦鎴愭祴璇?5. 鎸夌収TDD椤哄簭缁勭粐浠诲姟: 娴嬭瘯 鈫?妯″瀷 鈫?鏈嶅姟 鈫?API 鈫?UI
6. 鏍囪鍙苟琛屼换鍔?[P]
7. 鐢熸垚渚濊禆鍏崇郴鍥?```

## Phase 3.1: 椤圭洰璁剧疆
- [ ] T001 鍒涘缓椤圭洰缁撴瀯: `backend/` 鍜?`frontend/` 鐩綍
- [ ] T002 鍒濆鍖栧悗绔」鐩? `backend/requirements.txt` 鍖呭惈LangGraph, FastAPI, google-generativeai
- [ ] T003 鍒濆鍖栧墠绔」鐩? `frontend/package.json` 鍖呭惈React, Vite, TypeScript
- [ ] T004 [P] 閰嶇疆鍚庣浠ｇ爜璐ㄩ噺宸ュ叿: `backend/.pre-commit-config.yaml`
- [ ] T005 [P] 閰嶇疆鍓嶇浠ｇ爜璐ㄩ噺宸ュ叿: `frontend/.eslintrc.js`, `frontend/.prettierrc`

## Phase 3.2: 娴嬭瘯鍏堣 (TDD) 鈿狅笍 蹇呴』鍦?.3涔嬪墠瀹屾垚
**鍏抽敭: 杩欎簺娴嬭瘯蹇呴』鍏堢紪鍐欎笖蹇呴』澶辫触**

### 鍚堢害娴嬭瘯
- [ ] T006 [P] 鍚堢害娴嬭瘯 POST /api/inspiration: `backend/tests/contract/test_inspiration_post.py`
- [ ] T007 [P] 鍚堢害娴嬭瘯 POST /api/outline: `backend/tests/contract/test_outline_post.py`
- [ ] T008 [P] 鍚堢害娴嬭瘯 POST /api/novel/{id}/chapter: `backend/tests/contract/test_chapter_post.py`
- [ ] T009 [P] 鍚堢害娴嬭瘯 GET/PUT /api/novel/{id}/global-lines: `backend/tests/contract/test_global_lines.py`

### 闆嗘垚娴嬭瘯 (鍩轰簬鐢ㄦ埛鏁呬簨)
- [ ] T010 [P] 闆嗘垚娴嬭瘯: 鐏垫劅鈫掑ぇ绾茬敓鎴愭祦绋?`backend/tests/integration/test_outline_generation.py`
- [ ] T011 [P] 闆嗘垚娴嬭瘯: 绔犺妭鍒涗綔娴佺▼ `backend/tests/integration/test_chapter_creation.py`
- [ ] T012 [P] 闆嗘垚娴嬭瘯: 鍏ㄥ眬绾跨鐞?`backend/tests/integration/test_global_lines.py`
- [ ] T013 [P] 闆嗘垚娴嬭瘯: 鐢ㄦ埛淇敼褰卞搷鍒涗綔 `backend/tests/integration/test_user_modification.py`

## Phase 3.3: 鏍稿績瀹炵幇 (浠呭湪娴嬭瘯澶辫触鍚庡紑濮?

### 鏁版嵁妯″瀷瀹炵幇 [P]
- [ ] T014 [P] Inspiration妯″瀷: `backend/src/models/inspiration.py`
- [ ] T015 [P] Outline妯″瀷: `backend/src/models/outline.py`
- [ ] T016 [P] WorldEvent妯″瀷: `backend/src/models/world_event.py`
- [ ] T017 [P] Character妯″瀷: `backend/src/models/character.py`
- [ ] T018 [P] Relationship妯″瀷: `backend/src/models/relationship.py`
- [ ] T019 [P] Chapter妯″瀷: `backend/src/models/chapter.py`

### LangGraph鐘舵€佺鐞?- [ ] T020 NovelCreationState瀹氫箟: `backend/src/state/novel_creation.py`
- [ ] T021 Reducer鍑芥暟瀹炵幇: `backend/src/state/reducers.py`

### 鏍稿績鏈嶅姟灞?[P]
- [ ] T022 [P] 鐏垫劅澶勭悊鏈嶅姟: `backend/src/services/inspiration_service.py`
- [ ] T023 [P] 澶х翰鐢熸垚鏈嶅姟: `backend/src/services/outline_service.py`
- [ ] T024 [P] 绔犺妭鍒涗綔鏈嶅姟: `backend/src/services/chapter_service.py`
- [ ] T025 [P] 鍏ㄥ眬绾跨鐞嗘湇鍔? `backend/src/services/global_lines_service.py`
- [ ] T026 Gemini AI闆嗘垚鏈嶅姟: `backend/src/services/ai_service.py`

### API绔偣瀹炵幇
- [ ] T027 POST /api/inspiration: `backend/src/api/inspiration.py`
- [ ] T028 POST /api/outline: `backend/src/api/outline.py`
- [ ] T029 POST /api/novel/{id}/chapter: `backend/src/api/chapter.py`
- [ ] T030 GET/PUT /api/novel/{id}/global-lines: `backend/src/api/global_lines.py`

## Phase 3.4: 鍓嶇瀹炵幇

### React缁勪欢 [P]
- [ ] T031 [P] 鐏垫劅杈撳叆缁勪欢: `frontend/src/components/InspirationInput.tsx`
- [ ] T032 [P] 澶х翰灞曠ず缁勪欢: `frontend/src/components/OutlineView.tsx`
- [ ] T033 [P] 绔犺妭闃呰缁勪欢: `frontend/src/components/ChapterReader.tsx`
- [ ] T034 [P] 鍏ㄥ眬绾跨紪杈戝櫒: `frontend/src/components/GlobalLinesEditor.tsx`
- [ ] T035 [P] 鍒涗綔鎺у埗闈㈡澘: `frontend/src/components/CreationControl.tsx`

### 鐘舵€佺鐞嗗拰API璋冪敤
- [ ] T036 鍓嶇鐘舵€佺鐞? `frontend/src/store/novelStore.ts`
- [ ] T037 API瀹㈡埛绔? `frontend/src/services/api.ts`
- [ ] T038 瀹炴椂鏇存柊澶勭悊: `frontend/src/hooks/useNovelUpdates.ts`

## Phase 3.5: 闆嗘垚鍜屼紭鍖?
### 鍚庣闆嗘垚
- [ ] T039 SQLite鏁版嵁搴撻泦鎴? `backend/src/database/connection.py`
- [ ] T040 LangGraph鎸佷箙鍖栭厤缃? `backend/src/graph/persistence.py`
- [ ] T041 妫€鏌ョ偣瀛樺偍鍣? `backend/src/checkpoints/sqlite_checkpointer.py`
- [ ] T042 鏃ュ織鍜岀洃鎺? `backend/src/monitoring/logger.py`

### API璋冪敤浼樺寲
- [ ] T043 鎵归噺澶勭悊浼樺寲: `backend/src/optimization/batch_processing.py`
- [ ] T044 鏈湴缂撳瓨绛栫暐: `backend/src/optimization/caching.py`
- [ ] T045 鏉′欢鎵ц閫昏緫: `backend/src/optimization/conditional_execution.py`
- [ ] T046 Token浣跨敤缁熻: `backend/src/optimization/token_usage.py`

### 鍓嶇闆嗘垚
- [ ] T047 璺敱閰嶇疆: `frontend/src/router.tsx`
- [ ] T048 涓婚鍜屾牱寮? `frontend/src/styles/theme.ts`
- [ ] T049 閿欒杈圭晫澶勭悊: `frontend/src/components/ErrorBoundary.tsx`
- [ ] T050 鍔犺浇鐘舵€佺鐞? `frontend/src/components/LoadingSpinner.tsx`

## Phase 3.6: 瀹屽杽鍜屾祴璇?
### 鍗曞厓娴嬭瘯 [P]
- [ ] T051 [P] 妯″瀷鍗曞厓娴嬭瘯: `backend/tests/unit/test_models.py`
- [ ] T052 [P] 鏈嶅姟鍗曞厓娴嬭瘯: `backend/tests/unit/test_services.py`
- [ ] T053 [P] 宸ュ叿鍑芥暟娴嬭瘯: `backend/tests/unit/test_utils.py`
- [ ] T054 [P] 鍓嶇缁勪欢娴嬭瘯: `frontend/src/tests/components/`
- [ ] T055 [P] 鍓嶇Hook娴嬭瘯: `frontend/src/tests/hooks/`

### 鎬ц兘浼樺寲
- [ ] T056 绔犺妭鐢熸垚鎬ц兘娴嬭瘯: `backend/tests/performance/test_chapter_performance.py`
- [ ] T057 鍏ㄥ眬绾挎洿鏂版€ц兘: `backend/tests/performance/test_global_lines_performance.py`
- [ ] T058 鍓嶇娓叉煋浼樺寲: `frontend/src/optimization/performance.ts`

### 鏂囨。鍜岄儴缃?- [ ] T059 API鏂囨。鐢熸垚: `backend/docs/api.md`
- [ ] T060 鐢ㄦ埛鎸囧崡: `docs/user-guide.md`
- [ ] T061 閮ㄧ讲閰嶇疆: `docker-compose.yml`, `Dockerfile`
- [ ] T062 杩愯quickstart楠岃瘉: 鎵ц `quickstart.md` 鎵€鏈夋祴璇?
## 渚濊禆鍏崇郴
- T006-T013 蹇呴』鍦?T014-T061 涔嬪墠瀹屾垚 (娴嬭瘯鍏堣)
- T014-T019 蹇呴』鍦?T022-T026 涔嬪墠瀹屾垚 (妯″瀷鍏堜簬鏈嶅姟)
- T022-T026 蹇呴』鍦?T027-T030 涔嬪墠瀹屾垚 (鏈嶅姟鍏堜簬API)
- T031-T038 鍙互鍦?T027-T030 涔嬪悗骞惰杩涜
- 鎵€鏈夊疄鐜板繀椤诲湪浼樺寲鍜屾枃妗ｄ箣鍓嶅畬鎴?
## 骞惰鎵ц绀轰緥
```
# 鍚屾椂鍚姩鍚堢害娴嬭瘯:
Task: "鍚堢害娴嬭瘯 POST /api/inspiration" (T006)
Task: "鍚堢害娴嬭瘯 POST /api/outline" (T007) 
Task: "鍚堢害娴嬭瘯 POST /api/chapter" (T008)
Task: "鍚堢害娴嬭瘯鍏ㄥ眬绾緼PI" (T009)

# 鍚屾椂鍚姩妯″瀷瀹炵幇:
Task: "Inspiration妯″瀷" (T014)
Task: "Outline妯″瀷" (T015)
Task: "WorldEvent妯″瀷" (T016)
Task: "Character妯″瀷" (T017)
Task: "Relationship妯″瀷" (T018)
Task: "Chapter妯″瀷" (T019)

# 鍚屾椂鍚姩鍓嶇缁勪欢:
Task: "鐏垫劅杈撳叆缁勪欢" (T031)
Task: "澶х翰灞曠ず缁勪欢" (T032) 
Task: "绔犺妭闃呰缁勪欢" (T033)
Task: "鍏ㄥ眬绾跨紪杈戝櫒" (T034)
Task: "鍒涗綔鎺у埗闈㈡澘" (T035)
```

## 楠岃瘉妫€鏌ユ竻鍗?- [ ] 鎵€鏈夊悎绾﹂兘鏈夊搴旂殑娴嬭瘯
- [ ] 鎵€鏈夋暟鎹ā鍨嬪疄浣撻兘鏈夊疄鐜颁换鍔?- [ ] 娴嬭瘯浠诲姟鍦ㄥ疄鐜颁换鍔′箣鍓?- [ ] 骞惰浠诲姟鐪熸鐙珛
- [ ] 姣忎釜浠诲姟鎸囧畾浜嗗叿浣撴枃浠惰矾寰?- [ ] 娌℃湁澶氫釜[P]浠诲姟淇敼鍚屼竴涓枃浠?
## 娉ㄦ剰浜嬮」
- 涓ユ牸閬靛畧TDD娴佺▼: 鍏堝啓娴嬭瘯锛岄獙璇佸け璐ワ紝鍐嶅疄鐜?- 姣忎釜浠诲姟瀹屾垚鍚庢彁浜や唬鐮?- 鍏虫敞API璋冪敤浼樺寲鍜宼oken鑺傜渷
- 淇濇寔鍓嶅悗绔垎绂荤殑娓呮櫚鏋舵瀯
