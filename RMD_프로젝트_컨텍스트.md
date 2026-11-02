# Ragnarok Monster Derby (RMD) — 외부 세션용 프로젝트 컨텍스트

> 이 문서는 **저장소에 접근할 수 없는 다른 세션**에서 R&D(기획 조사·설계·밸런스 검토)를 할 때 붙여 넣는 배경 자료다.
> 기준일: 2026-10-30. 출처: 저장소 `RagnarokMonsterDerbyClient/Docs/` (00, 13, 14, 18번 문서, handoffs/Offline_Level_Design.md 등).
> 작성자 역할: 팀 내 **기획자(시스템 / 콘텐츠 / 레벨디자인)**.

---

## 1. 게임 개요

| 항목 | 내용 |
|---|---|
| 장르 | 포켓챔스형 **자동 레이스** + 라그나로크 IP 몬스터 |
| 플랫폼 | 모바일 **Portrait(세로)** 우선, WebGL/HTML5 병행 |
| 엔진 | Unity 6000.3.20f1 |
| 현재 단계 | 프로토타입 (기능 대부분 "기반 구현", 최종 그래픽·밸런스 투입 단계) |
| 목표 | 핵심 레이스 구조를 빠르게 검증한 뒤 라그나로크 IP·독자 요소 추가 |

플레이어는 레이스를 직접 조작하지 않는다. **몬스터 선택 + 가젯 장착 + 성장(훈련)** 이 결과를 결정한다.

## 2. 코어 루프

```text
Lobby(Home) → Race Preparation(Stage·Monster·Gadget 선택)
→ Race(자동 진행, 3·2·1·GO 4초 인트로) → Result(1~3위 시상대, 전체 순위)
→ NEXT(로비) / RETRY(같은 선택으로 준비 화면)
→ 레이스 완료 시 Training Card 1장 획득 → 로비에서 시간 훈련 → 몬스터 능력치 성장
```

## 3. 지형(구간) 시스템

- 기본 4지형: **Run / Swim / Climb / Fly**. (데이터 테이블에서는 Fly를 **Glide**라고 부른다.)
- 확장 가능: Jump, Slide, Fall, Landing, Transition, Start/Finish
- 몬스터는 지형별 능력치(Power)를 가진다. 표준값은 10이다.
- 현재 속도 공식: `속도 배율 = 1 + (Power - 10) × 0.1` → **이 공식을 최종 의도로 쓸지 미확정** (아래 7절)

### 레벨 구조 (레벨디자인 핵심)
- 자유 배치형 맵이 아니라 **완성된 구간 프리팹을 순서대로 이어 붙이는 일자형(선형) 코스**다.
- 계층: `Stage → Segment Set → Terrain Part → Segment Definition/Prefab`
  - **Segment Set Editor**: 길이·높이·테마·태그 결정
  - **Stage Editor**: 완성된 Set의 순서·연결·카메라만 설정. 이어서 Validate → Bake → Quick Test
- 구간끼리는 Entry/Exit Socket으로 자동 연결된다. 카메라 연출(FOV·Offset 등)은 구간마다 프리셋(Default/Close/Wide/Right Quarter/Cinematic)을 고른다.
- 설계 원칙: 기획자가 Transform·카메라·콜라이더를 직접 다루지 않고 **짧은 스테이지를 많이 만들고 재조합**한다.
- 예시 코스: `Start → Run → Swim → Run Curve → Climb → Fly → Finish`
- 실제 측정 예 (Test_Stage): Run 21m → Climb 12m → Fly 11.18m, 총 44.18m

## 4. 몬스터 · 가젯

### 몬스터 (데이터상 Costume_Table)
- 포링 계열이 기본이다. 오리지널 캐릭터 = 포링 + 다른 라그나로크 몬스터 디자인 결합.
- 현재 오프라인 보유: Costume 110001 / 220001 / 330001 / 460001 (4종)
- 로비 시연 모델: 포링, 코르누스, 크리미, 세비지베베, 데저트울프
- 최초 능력치: Config_Table `Status.Start.Run/Swim/Glide/Climb` = 각 10

### 가젯
| 타입 | 동작 | 현재 예시 |
|---|---|---|
| Magic(탑승형) | 몬스터 외형 유지 + 탈것 | Car(Run), BasketBoat(Swim), Rocket(Climb), PaperAirplane(Fly) |
| Transformation(변신형) | 몬스터 외형을 숨기고 변신 | Unicorn(Run/Fly) |

- 해당 지형에 들어가면 자동 발동하고, 지형이 바뀌면 해제된다.
- 성능 요소: 속도·가속, 사용 시간, Stage당 최대 사용 횟수, 최소 발동 구간 길이, 같은 지형이 이어지면 효과 유지
- 수치: Gadget_Table `GADGET_SPEED`는 100=1%, 10000=100%. 기본 이동거리에만 더하고, 스탯으로 늘어난 추가거리에는 곱하지 않는다.
- 현재 보유 Gadget ID: 111100001 / 111200002 / 111300003 / 111400004. 미장착도 선택할 수 있다.
- 가젯 성장(레벨별 성능)은 **아직 없다**. 레벨 표시는 임시값이다.

## 5. 성장 — Training Card (레이스 외 성장 콘텐츠)
- 슬롯 최대 4개. 1～3번은 기본 해제, 4번은 Trophy 100 이상에서 해제. 동시에 하나만 훈련할 수 있다.
- 슬롯 상태: Locked / Empty / Ready / Training / Complete
- 카드 등급: Normal / Rare / Unique / Legendary × 주력 Power(Run/Swim/Climb/Fly)
- 보상: Training Token(지형 × 등급)을 받자마자 몬스터 Power와 XP로 환산한다. 재화는 Coin/Gem.
- Token 등급 효율: Normal 1 / Rare 3 / Unique 8 / Legendary 20
- 추가 받기: Gem을 써서 기본 포인트 합계의 50%를 주력 Power에 더한다.

| 등급 | 실제 시간 | Coin | 포인트 | 추가 비용 |
|---|---:|---:|---:|---:|
| Normal | 30분 | 20～40 | 2～3 | 20 Gem |
| Rare | 1시간 | 50～90 | 4～6 | 40 Gem |
| Unique | 3시간 | 100～180 | 7～10 | 80 Gem |
| Legendary | 8시간 | 200～350 | 11～16 | 120 Gem |

(현재 QA를 위해 모든 카드가 임시로 10초로 설정되어 있다.)

## 6. 데이터 테이블 (기획 조정 지점)

원본은 Excel이다. 추출 툴로 Client/Server에 반영한다. 테이블 목록:

`BaseSpeed, BoostBonusType, Config, Costume, CostumeGrade, Currency, Gadget, GadgetDistanceType, GadgetGrade, GadgetLevel, GadgetPiece, GadgetType, RaceType, Reward, RewardGroup, RewardPool, Stage, StageMatchmaking, StringText, TrainingBagTimer, TrainingToken`

| 목적 | 테이블 / 필드 | 현재 값·규칙 |
|---|---|---|
| 지형별 기본 속도 | BaseSpeed `SECOND_VALUE`(0.1초 단위) / `MOVE_VALUE`(m) | Run·Fly 10m/5초 (=2m/s), Swim·Climb 10m/10초 (=1m/s) |
| 참가자 상대 능력치 | BaseSpeed `STATUS_POINT` / `MOVEUP_VALUE` | 1 / 10 (100mm). 최저 참가자 대비 차이 100까지 반영. 함부로 바꾸지 않음 |
| 가젯 증가율 | Gadget `RACE_TYPE` / `GADGET_SPEED` | 100 = 1% |
| 봇 수·능력치·장비 | StageMatchmaking | 플레이어 포함 4～6명 |
| 진입·승패·보너스 | Stage / BoostBonusType | 트로피 진입 조건, 승패·최초 포인트, 속도 부스트 |
| 최초 능력치 | Config `Status.Start.*` | 각 10 |

- 레이스 판정은 서버와 클라이언트가 공유하는 **Race Simulation Core**가 계산한다. 같은 입력이면 같은 결과가 나오는 결정적 구조이고, Replay로 검증할 수 있다.
- 매칭과 부스트 적용은 현재 **오프라인 개발용 정책**이며, 최종 서버 설계와는 별개다.
- 수치를 바꿀 때는 **ID·필드·타입·배열 순서·단위를 그대로 유지**해야 한다.

## 7. 미확정 기획 결정 (R&D 우선 후보)

1. Terrain Power가 **실제 속도**를 바꿀지, **시뮬레이션 결과**에만 반영할지
2. **Start/Finish Boost**의 발동 조건, 속도 배율, 지속 시간, 가젯과의 중첩 규칙
3. **프로토타입 Stage 5종**의 길이, 지형 비율, 추천 가젯, 난이도
4. 가젯 타입별 최종 제작 수량과 Magic/탑승/Transformation 비율
5. 가젯 성장(레벨별 성능) 설계: GadgetLevel / GadgetPiece 테이블은 있으나 계산 로직이 없음
6. 라그나로크 BGM/SFX 사용 권한
7. 미구현 아웃게임: Costume Inventory, 전체 Gadget Inventory, 로비 더미 메뉴 기능
8. 감속 가젯(현재 데이터 0, 코드 경로는 있음)의 기획 활용

## 8. 개발 툴 (기획자가 직접 쓰는 것)

Segment Set Editor, Stage Editor, Camera Profile, Monster Editor, Gadget Editor, Podium Set Editor, Training Setup, ExcelExport_Tool, 매칭 테이블 검증 창(`RMD(new) → Tools → 콘텐츠 제작 → 매칭 테이블 검증`), Local Data Storage Data Editor(계정 초기화)

## 9. 팀 규칙 중 기획 산출물에 영향을 주는 것

- 게임 설계는 **기존 Race / StageDefinition / Segment Set / Monster / Gadget 구조**를 기준으로 한다. 구조를 갈아엎는 제안은 Decision Log 승인이 필요하다.
- 확정된 결정은 `Docs/08_DECISION_LOG.md`에 기록된다. AI의 제안은 승인 전까지 확정이 아니다.
- 콘텐츠·시스템별 작업 문서는 `Docs/handoffs/*.md`, 현재 현황은 `Docs/codex_handoff.md`에 있다.

---

## 10. R&D 결과를 돌려줄 때의 형식 (이 세션 → RMD 세션 적용용)

다른 세션에서 결론이 나면 아래 형식으로 정리해 주면 RMD 세션에서 바로 적용하기 쉽다.

```markdown
# [주제] R&D 결과
- 기준일 / 참고 자료(출처·추정 여부 표시)
## 결론 요약 (3줄)
## 제안 내용
- 대상 시스템: (Stage / Segment Set / Monster / Gadget / Training / 매칭 …)
- 변경 대상 테이블·필드: (예: Gadget_Table.GADGET_SPEED) — 현재값 → 제안값, 단위
- 새로 필요한 필드/테이블 (있다면 이유)
## 근거 (계산식, 시뮬레이션, 레퍼런스 게임)
## 미결 사항 / 확인이 필요한 결정
## 적용 시 영향 범위 (코드 변경 필요 여부, 서버 Core 영향 여부)
```
