**重要说明（2025-09-13）**：当前项目未集成 LangGraph；文档中提及 LangGraph 的内容为后续规划，不影响当前实现。

# Data Model: AI鑷姩灏忚鍒涗綔骞冲彴

## 鏍稿績瀹炰綋

### 1. 鐏垫劅鍒涙剰 (Inspiration)
```typescript
interface Inspiration {
  id: string
  title: string
  description: string  // 鐢ㄦ埛鎻愪緵鐨勬ā绯婄伒鎰?  genre: string[]      // 棰樻潗绫诲瀷
  style: string        // 鍐欎綔椋庢牸
  target_chapters: number  // 鐩爣绔犺妭鏁?  created_at: datetime
  updated_at: datetime
}
```

### 2. 灏忚澶х翰 (Outline)
```typescript
interface Outline {
  id: string
  inspiration_id: string
  title: string
  summary: string      // 鏁翠綋鏁呬簨姒傝
  chapters: ChapterOutline[]  // 绔犺妭澶х翰鍒楄〃
  created_at: datetime
}

interface ChapterOutline {
  chapter_number: number
  title: string
  summary: string      // 鏈珷鑺傛瑕?  key_events: string[] // 鍏抽敭浜嬩欢
  characters_involved: string[]  // 娑夊強瑙掕壊
}
```

### 3. 涓栫晫绾?(Worldline)
```typescript
interface WorldEvent {
  id: string
  novel_id: string
  event_type: 'geography' | 'history' | 'culture' | 'technology' | 'magic'
  description: string
  timestamp: string    // 鏁呬簨鍐呮椂闂存埑
  importance: 'major' | 'minor' | 'background'
  created_at: datetime
  updated_at: datetime
}
```

### 4. 浜虹墿绾?(Characterline)
```typescript
interface Character {
  id: string
  novel_id: string
  name: string
  bio: string          // 鑳屾櫙鏁呬簨
  personality: string  // 鎬ф牸鐗圭偣
  appearance: string   // 澶栬矊鎻忚堪
  skills: string[]     // 鎶€鑳借兘鍔?  relationships: CharacterRelationship[]
  development_arc: CharacterDevelopment[]
  created_at: datetime
  updated_at: datetime
}

interface CharacterRelationship {
  character_id: string
  target_character_id: string
  relationship_type: string  // 鏈嬪弸銆佹晫浜恒€佹亱浜虹瓑
  description: string
}

interface CharacterDevelopment {
  character_id: string
  chapter_number: number
  development: string  // 鎴愰暱鍙樺寲鎻忚堪
}
```

### 5. 鎰熸儏绾?(RelationshipLine)
```typescript
interface Relationship {
  id: string
  novel_id: string
  character1_id: string
  character2_id: string
  relationship_type: 'romantic' | 'friendship' | 'rivalry' | 'family'
  current_status: string     // 褰撳墠鍏崇郴鐘舵€?  development: RelationshipChange[]
  created_at: datetime
  updated_at: datetime
}

interface RelationshipChange {
  relationship_id: string
  chapter_number: number
  change_description: string  // 鍏崇郴鍙樺寲鎻忚堪
  intensity: number          // 鍏崇郴寮哄害 1-10
}
```

### 6. 绔犺妭鍐呭 (ChapterContent)
```typescript
interface Chapter {
  id: string
  novel_id: string
  chapter_number: number
  title: string
  content: string      // 绔犺妭姝ｆ枃鍐呭
  word_count: number
  writing_style: string  // 浣跨敤鐨勫啓浣滈鏍?  references: ChapterReference[]  // 寮曠敤鐨勫叏灞€绾垮厓绱?  created_at: datetime
  updated_at: datetime
}

interface ChapterReference {
  chapter_id: string
  reference_type: 'world' | 'character' | 'relationship'
  reference_id: string
  context: string      // 鍦ㄦ枃涓殑鍏蜂綋寮曠敤
}
```

## 鐘舵€佺鐞?(LangGraph State)

### NovelCreationState
```python
class NovelCreationState(TypedDict):
    # 鍒涗綔娴佺▼鐘舵€?    current_chapter: int
    total_chapters: int
    status: Literal["outlining", "writing", "paused", "completed"]
    
    # 鍏ㄥ眬绾挎暟鎹簱锛堜娇鐢╮educer纭繚杩藉姞鑰岄潪瑕嗙洊锛?    worldline: Annotated[List[WorldEvent], add_events]
    characterline: Annotated[List[CharacterDevelopment], add_developments]  
    relationshipline: Annotated[List[RelationshipChange], add_relationships]
    
    # 鍒涗綔鍐呭
    outline: Outline
    chapters: Annotated[List[Chapter], add_chapters]
    
    # 鐢ㄦ埛浜や簰
    user_feedback: Optional[UserFeedback]
    last_modified: Dict[str, datetime]
    
    # 鎬ц兘浼樺寲
    cached_context: Dict[str, Any]  # 缂撳瓨鍑忓皯API璋冪敤
    api_call_count: int             # API璋冪敤缁熻
```

## 鍏崇郴鍥?
```
Inspiration 鈫?Outline 鈫?Chapter
    鈫?          鈫?         鈫?Worldline   Characterline RelationshipLine
    鈫?          鈫?         鈫?Chapter 鈫愨攢鈹€鈹€ ChapterReference
```

## 楠岃瘉瑙勫垯

1. **涓€鑷存€ч獙璇?*: 鏂扮珷鑺傚唴瀹瑰繀椤讳笌鐜版湁鍏ㄥ眬绾夸竴鑷?2. **杩炵画鎬ч獙璇?*: 瑙掕壊鍙戝睍鍜屽叧绯诲彉鍖栧繀椤昏繛璐?3. **鍐茬獊妫€娴?*: 鑷姩妫€娴嬪叏灞€绾夸慨鏀瑰鑷寸殑鍓ф儏鍐茬獊
4. **瀹屾暣鎬ч獙璇?*: 鍏抽敭鏁呬簨鍏冪礌蹇呴』瀹屾暣瀹氫箟

## 绱㈠紩浼樺寲

- `inspiration_id` 绱㈠紩鐢ㄤ簬蹇€熸煡璇㈠垱浣滀細璇?- `chapter_number` 绱㈠紩鐢ㄤ簬椤哄簭璁块棶绔犺妭
- `character_id` 绱㈠紩鐢ㄤ簬瑙掕壊鐩稿叧鏌ヨ
- 澶嶅悎绱㈠紩鐢ㄤ簬棰戠箒鐨勫叧鑱旀煡璇
