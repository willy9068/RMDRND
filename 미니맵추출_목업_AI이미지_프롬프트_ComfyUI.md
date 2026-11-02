# 미니맵 추출 기획서 — 목업 이미지 · AI 이미지 프롬프트 (ComfyUI용)

> 2026-10-30 · 양식은 `오캉과엄마_아빠의기억_AI이미지_프롬프트_ComfyUI.md`를 따랐습니다. 프롬프트는 영어로 썼습니다(대부분의 모델이 영어에서 안정적).
> 대상 기획서: `기획서_미니맵추출_v0.2.md`의 **4-1 추출 결과 목업**(`07_목업_타일배치_결과.jpg`)과 **7절 테마 블록 세트 목업**(`08_목업_테마블록세트.jpg`)을 교체합니다. 레퍼런스 이미지 01～06은 그대로 둡니다.
> 저는 이미지를 직접 만들 수 없고 ComfyUI도 실행해 보지 못했습니다. **결과가 어떻게 나오는지는 확인하지 못했으니** 0-1의 첫 시험으로 먼저 확인하세요.
> 이 이미지는 **기획 이해용 목업**입니다. 아트팀의 최종 리소스가 아니며, 기획서에도 "목업"이라고 표시합니다.

---

## 0. 먼저 읽을 것

### 0-1. 사용 순서
1. 2장 **스타일 블록**을 모든 프롬프트 앞에 한 글자도 바꾸지 말고 붙입니다.
2. **먼저 2장만** 만듭니다: ① 달리기 윗면 텍스처(`tex_run_top`) ② 블록 앞면 텍스처(`tex_front`). 둘을 위아래로 붙였을 때 **한 블록처럼** 보이면 나머지를 진행합니다. 안 맞으면 모델·LoRA부터 바꿉니다.
3. 항목당 4장 이상 뽑아 **직접 고르고**, 고른 이유와 고친 내용을 7장 기록표에 씁니다.
4. 고른 재질 이미지를 `_planner/미니맵추출_기획서/기획서_미니맵추출_images/ai_src/`에 넣고 말씀해 주시면, 제가 5장 순서대로 **타일 8장과 목업 2장을 코드로 조립**합니다.

### 0-2. 왜 "재질만 AI, 조립은 코드"인가 (중요)
- 이 목업이 보여 줘야 하는 핵심은 **타일 순서·길이·높이가 정확하게 이어지는 것**입니다(Q5 타일 1:1, Q9 이음매 균일).
- AI는 **정확한 길이·비율·이음매**를 지키지 못합니다. 코스 전체를 한 장으로 뽑으면 그럴듯해 보여도 타일 순서와 높이가 기획서 규칙과 달라지고, 그 그림이 오히려 오해를 만듭니다.
- 그래서 **AI는 겉모습(재질·색·외곽선)만** 만들고, 타일 모양과 배치는 **코드가 규칙대로** 만듭니다. 이렇게 하면 이음매가 항상 맞고, 테마를 바꿀 때 재질만 다시 뽑으면 됩니다.
- 코스 전체를 한 장으로 뽑는 프롬프트(4-5)도 넣었지만 **분위기 참고용**이고, 기획서 목업으로는 쓰지 않습니다.

### 0-3. ComfyUI를 써도 되는가
**쓰셔도 됩니다. 단, 아래를 지켜야 합니다.**
- **기록:** 모델 이름, 프롬프트, 고른 이유, 손본 내용을 7장 기록표와 일일 히스토리에 남기세요. AI만 쓰고 기획 의도·수정·검증이 안 보이면 문제가 될 수 있습니다.
- **사내 규정:** AI 생성 이미지 사용 허용 여부, 로컬 모델 허용 여부는 **확인하지 못했습니다.** 위키에 올리기 전에 확인하세요.
- **모델 라이선스:** 체크포인트/LoRA마다 다릅니다. 상업 이용 가능 여부를 모델 페이지에서 직접 확인하고 모델 이름·버전·확인 날짜를 기록하세요.
- **기존 게임 이름을 프롬프트에 넣지 않습니다.** 레퍼런스 게임은 기획서의 레퍼런스 이미지로만 보여 주고, 생성 이미지가 그 게임을 그대로 닮지 않게 합니다.

### 0-4. 이 목업에서 AI가 약한 부분
- **이어 붙이는 무늬(seamless):** 좌우 끝이 맞아야 반복해 붙일 수 있습니다. 모델에 따라 타일링(seamless) 옵션·노드가 있을 수 있으니 **직접 확인**하세요. 없으면 5장의 "가운데 잘라 반복" 방법으로 맞춥니다.
- **원근:** 모델이 자꾸 대각선 옆면(아이소메트릭)을 그립니다. 이 기획은 **정면 + 윗면만** 있는 형태입니다(Q19). 네거티브에 넣어 두었지만 고를 때 확인하세요.
- **글자·숫자**는 넣지 않습니다. 타일 이름 같은 라벨은 코드로 씁니다.
- **투명 배경**은 단색 배경으로 뽑고 배경 제거(rembg 계열 노드 등)를 씁니다. 반복 텍스처는 배경 없이 화면을 꽉 채우게 뽑으므로 배경 제거가 필요 없습니다.

---

## 1. 아트 스타일 정리

| 항목 | 내용 |
|---|---|
| 기본 형태 | 옆에서 살짝 위로 본 **2.5D 블록**: 위쪽 = **윗면**(지형 무늬), 아래쪽 = **앞면**(두께). 대각선 옆면 없음 (Q19) |
| 윗면 : 앞면 | 약 **6 : 4** (레퍼런스 관찰 기준, 목업용 시작값) |
| 외곽선 | 굵고 일정한 진한 남색·검정 계열, 모서리 둥글게 |
| 색 | 블록 몸체 = **테마 1색 계열**, 지형은 **윗면 무늬**로 구분 (Q8, Q15) |
| 지형 무늬 | 달리기 = 밝은 모래/흙 단색 + 가장자리 잔디 테두리 / 수영 = 파란 물결 / 등반 = 무늬 없는 테마색 기둥(맨 위는 달리기 윗면으로 대체) / 활공 = 그리지 않음 (Q6) |
| 시작·도착 | 흑백 체크무늬 이미지, 전 테마 공통 1장을 툴이 반복 사용 (Q20) |
| 테마 | 1차 `Common`(기본), 2차 놀이동산 (Q22) |
| 화면에서 보이는 크기 | 썸네일까지 줄어듦 → **무늬는 크고 단순하게**, 가는 선·작은 장식 금지 |
| 금지 | 대각선 옆면, 3D 렌더, 사진, 글자, 캐릭터, 장식 소품(나무·풍선·깃발) |

### 1-1. 색 팔레트 (시작값, 보고 조정)

| 용도 | Common (기본) | 놀이동산 (2차) |
|---|---|---|
| 외곽선 | #1E2240 | #2A1E3A |
| 블록 앞면(몸체) | #C68A4E 흙 갈색 | #E07BB0 분홍 |
| 앞면 아래 그림자 | #9C6436 | #B85A8E |
| 달리기 윗면 | #F2C48A 모래 | #FFE08A 노랑 |
| 윗면 가장자리 테두리 | #8CCB5A 잔디 | #7FD6E8 하늘 |
| 수영 윗면 | #3F8EDB 파랑 | #4FA8F0 파랑 |
| 물결 선 | #BFE3FF | #DDF2FF |
| 체크무늬 | #FFFFFF / #1E1E1E (공통) | 공통 |

---

## 2. 스타일 블록 (모든 프롬프트 앞에 복사)

```
STYLE: 2D casual mobile game UI asset, flat cartoon style, clean flat colors
with very soft cel shading, thick uniform dark navy outlines, rounded corners,
simple bold shapes readable at very small size, orthographic side view, no
perspective, no text, no watermark
```

### 공통 네거티브 프롬프트
```
text, letters, numbers, watermark, logo, signature, 3d render, photo,
realistic, isometric, perspective, diagonal side face, visible side wall,
vanishing point, depth of field, characters, people, animals, trees, flags,
balloons, props, decorations, gradient background, noise, grain, blurry,
thin sketchy lines, messy lines, busy pattern, tiny details
```

### ComfyUI 설정 요령 (확인 못 한 부분은 표시)
- 모델: 상업 이용이 가능한 체크포인트. **[라이선스 직접 확인 필요]** 평면 일러스트·아이콘에 강한 모델이 맞습니다.
- 해상도: 반복 텍스처는 **가로로 긴 비율**(예: 1536×384 = 4:1)로 뽑아 잘라 씁니다. 체크무늬·기둥 윗면 조각은 1024×1024.
- **시드 고정:** 같은 테마의 재질(윗면·앞면·물결·기둥)은 시드를 고정하고 묘사만 바꿉니다. 그래야 외곽선 굵기·색감이 맞습니다.
- **반복 무늬:** 타일링(seamless) 옵션·노드를 쓸 수 있으면 켭니다. **[설치 환경마다 다름, 직접 확인]**
- 같은 프롬프트로 최소 4장(배치 4) 뽑고 고릅니다.
- 워크플로 JSON을 `_planner/미니맵추출_기획서/기획서_미니맵추출_images/ai_src/`에 함께 보관합니다.

---

## 3. 이미지 목록과 파일 규격

우선순위: ★=먼저 / ☆=그다음 / ○=여유 있을 때

### 3-1. AI로 뽑는 것 (재질) — 테마마다 1세트

| # | 구분 | 파일명 | 생성 크기 | 배경 | 우선 |
|---|---|---|---|---|---|
| 1 | 달리기 윗면 텍스처 (반복) | tex_run_top_<테마>.png | 1536×384 | 꽉 채움 | ★ 첫 시험 ① |
| 2 | 블록 앞면 텍스처 (반복) | tex_front_<테마>.png | 1536×384 | 꽉 채움 | ★ 첫 시험 ② |
| 3 | 수영 윗면 텍스처 (반복, 물결) | tex_swim_top_<테마>.png | 1536×384 | 꽉 채움 | ★ |
| 4 | 등반 기둥 면 (세로 반복) | tex_column_<테마>.png | 384×1536 | 꽉 채움 | ★ |
| 5 | 기둥 윗면 조각 (선택, 기획서는 달리기 윗면으로 대체) | cap_<테마>.png | 1024×1024 | 투명 | ☆ |
| 6 | 물웅덩이 테두리 (입수·출수용) | tex_pool_edge_<테마>.png | 1024×1024 | 투명 | ☆ |
| 7 | 시작·도착 체크무늬 (공통) | checker.png | 1024×1024 | 투명 | ☆ |
| 8 | 코스 전체 분위기 참고 (목업으로 안 씀) | mood_course_<테마>.png | 1536×640 | 단색 | ○ |

### 3-2. 코드로 조립하는 것 (5장)

| # | 결과 | 파일명 | 크기(px) | 쓰는 곳 |
|---|---|---|---|---|
| A1～A8 | 타일 블록 8장 (START, RUN_LOOP, SWIM_START, SWIM_LOOP, SWIM_EXIT, CLIMB_START, CLIMB_LOOP, FINISH) | block_<타일>_<테마>.png | 2m = 128px 기준 | 기획서 7절 |
| B1 | 테마 블록 세트 한눈에 보기 | 08_목업_테마블록세트.jpg (교체) | 약 900×450 | 기획서 7절 |
| B2 | 추출 결과 목업 (타일 순서 → 블록 배치) | 07_목업_타일배치_결과.jpg (교체) | 약 1200×450 | 기획서 4-1 |
| B3 ○ | 준비 화면에 얹은 모습 | 09_목업_준비화면_적용.jpg (신규) | 1080×1920 일부 | 기획서 5절 |

※ 목업은 기획 설명용이라 **2m = 128px**로 크게 만듭니다(기획서의 해상도 제안 64px과 별개).
※ GLIDE_LOOP는 이미지가 없습니다(빈칸, Q6).

---

## 4. 프롬프트 (각각 앞에 2장 스타일 블록을 붙임)

> 형식: `[스타일 블록] + 아래 본문`. 투명 배경이 필요한 것은 끝에 `on a plain white background, isolated, centered`를 붙이고 후처리로 배경을 지웁니다.

### 4-1. 달리기 윗면 텍스처 `tex_run_top` ★ — 첫 시험 ①
```
a long horizontal strip of flat cartoon ground surface seen from slightly
above, smooth light sand colored dirt path filling the whole strip, a thin
bright green grass border along the top edge only, a thick dark navy outline
along the top edge, very simple, almost flat color with subtle soft shading,
seamless horizontally tileable texture, fills the entire image edge to edge
```
메모: 무늬가 거의 없는 **단색에 가까운 것**을 고릅니다. 썸네일로 줄였을 때 모래색 면으로 읽히면 충분합니다. 아래쪽 가장자리에는 선을 넣지 않습니다(앞면과 붙는 자리).

### 4-2. 블록 앞면 텍스처 `tex_front` ★ — 첫 시험 ②
```
a long horizontal strip of the front side of a flat cartoon earth block,
solid warm brown clay color filling the whole strip, slightly darker brown
shadow band along the bottom edge, a thick dark navy outline along the
bottom edge, no texture details, no rocks, very simple flat color, seamless
horizontally tileable texture, fills the entire image edge to edge
```
메모: 4-1과 **같은 시드**. 위아래로 붙였을 때 외곽선 굵기·채도가 맞는지 확인합니다. 위쪽 가장자리에는 선을 넣지 않습니다(윗면과 붙는 자리).

### 4-3. 수영 윗면 텍스처 `tex_swim_top` ★
```
a long horizontal strip of flat cartoon water surface seen from slightly
above, bright blue water filling the whole strip, evenly spaced simple
light blue wavy lines running horizontally in two or three rows, a thick
dark navy outline along the top edge, very simple, seamless horizontally
tileable texture, fills the entire image edge to edge
```
메모: 물결 줄은 **2～3줄, 굵고 간격이 고른 것**. 줄이 많거나 가늘면 썸네일에서 뭉개집니다. 4-1과 같은 시드.

### 4-4. 등반 기둥 면 `tex_column` ★
```
a tall vertical strip of the front side of a flat cartoon earth pillar,
solid warm brown clay color filling the whole strip, a slightly lighter
vertical highlight band on the left, thick dark navy outlines on the left
and right edges, no texture details, very simple flat color, seamless
vertically tileable texture, fills the entire image edge to edge
```
메모: 등반 전용 무늬는 넣지 않습니다(Q15). 앞면(4-2)과 **같은 색**이어야 바닥 블록과 이어져 보입니다.

### 4-5. 기둥 윗면 조각 `cap` ☆ (선택)
```
a single short flat cartoon block cap piece, the top surface of a pillar
seen from slightly above, light sand colored top with a thin bright green
grass rim, thick dark navy outline, rounded corners, small and simple,
on a plain white background, isolated, centered
```
메모: 기획서는 기둥 맨 위를 **달리기 윗면을 잘라 대체**합니다(추가 리소스 없음). 이 조각은 그 결과가 어색할 때만 씁니다.

### 4-6. 물웅덩이 테두리 `tex_pool_edge` ☆
```
a single vertical edge piece of a flat cartoon pool, where light sand ground
meets bright blue water, a short sand colored rim on the left and water on
the right, thick dark navy outline, simple and flat, on a plain white
background, isolated, centered
```
메모: 코드가 이 조각을 SWIM_START에는 그대로, SWIM_EXIT에는 **좌우 반전**해서 붙입니다. 결과가 어색하면 이 조각 없이 "모래색 짧은 조각"을 코드로 그려도 됩니다.

### 4-7. 시작·도착 체크무늬 `checker` ☆ (전 테마 공통 1장)
```
a narrow vertical racing finish line strip, black and white checkered
pattern in two columns and six rows, thick dark navy outline, rounded
corners, flat, on a plain white background, isolated, centered
```
메모: 이 **이미지 1장**을 툴이 모든 맵의 START·FINISH 끝에 붙여 넣어 반복 사용합니다(코드로 그리지 않음). 지금 목업 07·08도 이 이미지를 씁니다. 칸 수가 들쭉날쭉하면 다른 후보를 고르거나 아트팀이 다듬습니다.

### 4-8. 코스 전체 분위기 참고 `mood_course` ○ (목업으로 쓰지 않음)
```
a side view diagram of a short linear race course made of flat cartoon
blocks floating on a plain light blue background, a low sand colored block
on the left, a blue water pool block, a tall brown pillar rising up, a
higher sand block on top, then an empty gap, then a lower block at the
right end, each block shows a top surface strip and a front strip only,
thick dark navy outlines, rounded corners, plenty of empty space around
```
메모: **0-2 이유로 기획서 목업에 넣지 않습니다.** 블록 색·외곽선 느낌이 마음에 들면 그 이미지를 IP-Adapter 계열 노드의 스타일 참조로 4-1～4-4에 넣어 볼 수 있습니다(가중치 0.3～0.5부터) **[직접 확인 필요]**.

### 4-9. 놀이동산 테마 (2차)
4-1～4-6과 **같은 문장**에서 색 단어만 1-1 팔레트의 놀이동산 열로 바꿉니다.

| 바꿀 단어 | Common | 놀이동산 |
|---|---|---|
| 윗면 | light sand colored dirt path | pastel yellow candy stripe path (two soft tones) |
| 가장자리 테두리 | bright green grass border | light sky blue trim border |
| 앞면·기둥 | solid warm brown clay color | solid bubblegum pink color |
| 물 | bright blue water | bright aqua blue water |

메모: 놀이동산은 무늬를 넣고 싶어지지만, **썸네일 가독성** 때문에 줄무늬 2톤 정도까지만 씁니다. 장식(풍선·깃발·회전목마)은 넣지 않습니다.

---

## 5. 후처리와 조립 (코드, 제가 진행)

1. **반복 맞추기:** 반복 텍스처의 좌우 끝이 안 맞으면, 가로 가운데 1/2을 잘라 반복합니다. 이음매가 보이면 다른 후보를 고릅니다.
2. **크기 맞추기:** 2m = 128px 기준. 윗면 : 앞면 = 6 : 4, 블록 전체 두께는 목업 기준 약 80px(시작값).
3. **타일 조립 (A1～A8):** 타일마다 실제 길이로 자릅니다.
   - RUN_LOOP = 윗면(달리기) + 앞면, 가로 2m
   - SWIM_START / SWIM_LOOP / SWIM_EXIT = 윗면(수영) + 앞면, 가로 2m, 시작·끝에 물웅덩이 테두리
   - CLIMB_START = 기둥 2m + 맨 아래 땅 / CLIMB_LOOP = 기둥 2m (둘 다 앞에 바닥 없음) (맨 위는 툴이 달리기 윗면으로 대체)
   - START / FINISH = 달리기 블록 (체크무늬는 블록에 넣지 않음, 공통 이미지를 툴이 붙여 넣는 규칙 Q20)
4. **목업 조립 (B1, B2):** 지금 목업과 같은 타일 순서·위치 계산으로 배치하고, 체크무늬 이미지를 START 앞쪽 끝·FINISH 끝에 붙여 넣습니다. 활공은 빈칸, 겹침은 뒤 타일이 위.
5. **라벨:** "목업(이해용)", 타일 이름표는 코드(폰트)로 씁니다.
6. 원본은 `ai_src/`에, 조립 결과는 `기획서_미니맵추출_images/`에 같은 이름으로 덮어씁니다(07, 08). 기획서 v0.2의 이미지 경로는 그대로라 다시 고칠 필요가 없습니다.

## 6. 판단 기준 (고를 때)
- 윗면과 앞면을 붙였을 때 **한 블록처럼** 보이는가 (외곽선 굵기, 채도, 빛 방향)
- **대각선 옆면이 없는가** (정면 + 윗면만)
- 썸네일 크기(가로 200px 정도)로 줄여도 **달리기·수영·등반이 구분되는가**
- 반복해 붙였을 때 **이음매가 안 보이는가**
- 등반 기둥이 바닥 블록과 **같은 몸체 색**인가
- 장식·글자·캐릭터가 섞이지 않았는가
- 레퍼런스 게임의 블록을 그대로 닮지 않았는가 (색·외곽선·모서리 둥글기 비교)

## 7. 선택 기록표
| 파일 | 모델/LoRA(버전·라이선스 확인일) | 프롬프트 수정 | 시드 | 뽑은 수 | 고른 이유 | 직접 고친 내용 |
|---|---|---|---|---|---|---|
| tex_run_top_Common | | | | | | |
| tex_front_Common | | | | | | |
| tex_swim_top_Common | | | | | | |
| tex_column_Common | | | | | | |
(이후 행 추가)
