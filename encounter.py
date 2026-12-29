from __future__ import annotations

import json
import random
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

KST = timezone(timedelta(hours=9))
ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
LOGS_DIR = ROOT / "logs"
STATUS_PATH = DATA_DIR / "status.json"
README_PATH = ROOT / "README.md"
COMMIT_MSG_PATH = ROOT / ".commit_msg"

START_MARKER = "<!-- ENCOUNTER:START -->"
END_MARKER = "<!-- ENCOUNTER:END -->"

TITLES = [
    (1, "방랑하는 초보 모험가"),
    (3, "랜덤 인카운터 수집가"),
    (5, "버그 사냥꾼"),
    (8, "커피 중독 마법사"),
    (12, "코드 던전 탐험가"),
    (16, "야근 생존자"),
    (20, "아키텍트 현자"),
    (25, "전설의 잔디 수호자"),
    (35, "세계수의 관리자"),
]

MONSTERS = [
    ("NullPointerException", "야생의"),
    ("InfiniteLoop", "잠자는"),
    ("MergeConflict", "거대한"),
    ("CORS 에러", "변덕스러운"),
    ("Heisenbug", "전설의"),
    ("MemoryLeak", "그림자 속의"),
    ("TypeError", "분노한"),
    ("404 Not Found", "길 잃은"),
    ("500 Internal Server Error", "폭주하는"),
    ("레거시 스파게티 코드", "고대의"),
    ("오타(Typo)", "교활한"),
    ("의존성 지옥", "끝없는"),
    ("캐시 불일치", "수상한"),
    ("타임존 버그", "시간을 비트는"),
]

ACTIONS = [
    "StackOverflow 주문을 외웠다",
    "console.log를 난사했다",
    "일단 껐다가 다시 켰다",
    "아이스 아메리카노를 마시고 집중했다",
    "러버덕에게 진지하게 설명했다",
    "공식 문서를 정독했다",
    "git blame으로 범인을 추적했다",
    "기도 메타를 시전했다",
    "에디터를 닫고 산책을 다녀왔다",
]

ITEMS = [
    "식지 않는 아이스 아메리카노",
    "마법의 러버덕",
    "청축 기계식 키보드",
    "레거시 코드의 두루마리",
    "무한 리필 에너지 드링크",
    "전설의 10배속 개발자 안경",
    "노이즈 캔슬링 헤드폰",
    "자동 완성의 깃털펜",
    "행운의 단축키 부적",
    "초고속 Wi-Fi 수정구",
    "편안한 허리 쿠션",
    "다크 모드 망토",
]

NPCS = [
    ("지나가던 시니어 개발자", "핵심 팁을 한 줄 남기고 사라졌다.", 30, 10, 0),
    ("지친 PM", "갑자기 일정이 하루 늘었다며 기쁜 소식을 전했다.", 10, 20, 15),
    ("오픈소스 메인테이너", "PR에 LGTM 도장을 찍어주었다!", 35, 15, 5),
    ("길고양이", "키보드 위를 걸어가더니 의외로 버그를 고쳤다.", 25, 0, 20),
    ("수상한 상인", "반짝이는 스티커를 공짜로 나눠주었다.", 15, 25, 0),
    ("밤샘 중인 디자이너", "여분의 간식을 건네주었다.", 10, 5, 25),
]

PEACEFUL_EVENTS = [
    ("평화로운 하루", "아무 일도 일어나지 않았다. 가끔은 이런 날도 좋다.", 15, 5, 20),
    ("갑작스러운 영감", "샤워하다가 기가 막힌 아이디어가 떠올랐다!", 30, 10, 5),
    ("우연한 발견", "예전에 적어둔 메모에서 보물 같은 링크를 찾았다.", 20, 15, 5),
    ("완벽한 낮잠", "20분만 자려다 개운하게 일어났다. 체력이 회복되었다!", 10, 0, 30),
    ("랜덤 산책", "발길 닿는 대로 걷다 숨겨진 맛집을 발견했다.", 15, 10, 25),
]


def default_status() -> dict:
    return {
        "level": 1,
        "exp": 0,
        "max_exp": 100,
        "hp": 100,
        "max_hp": 100,
        "gold": 0,
        "day": 0,
        "last_date": "",
        "today_count": 0,
        "inventory": [],
        "recent_logs": [],
    }


def load_status() -> dict:
    if STATUS_PATH.exists():
        return json.loads(STATUS_PATH.read_text(encoding="utf-8"))
    return default_status()


def save_status(status: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    STATUS_PATH.write_text(
        json.dumps(status, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def get_title(level: int) -> str:
    current = TITLES[0][1]
    for req_lv, title in TITLES:
        if level >= req_lv:
            current = title
    return current


def progress_bar(current: int, maximum: int, length: int = 12) -> str:
    if maximum <= 0:
        return "░" * length
    filled = max(0, min(length, round(current / maximum * length)))
    return "█" * filled + "░" * (length - filled)


def run_encounter(status: dict) -> tuple[str, str, str]:
    roll = random.random()

    if roll < 0.45:
        monster, prefix = random.choice(MONSTERS)
        action = random.choice(ACTIONS)
        outcome = random.random()
        if outcome < 0.2:
            exp = random.randint(35, 55)
            gold = random.randint(25, 45)
            status["exp"] += exp
            status["gold"] += gold
            return (
                "💥",
                f"크리티컬! {prefix} `{monster}`을(를) 일격에 처치!",
                f"{prefix} **{monster}**이(가) 나타났다! {action}. **크리티컬 히트!** (+{exp} EXP, +{gold}G)",
            )
        elif outcome < 0.8:
            exp = random.randint(20, 35)
            gold = random.randint(10, 25)
            dmg = random.randint(5, 18)
            status["exp"] += exp
            status["gold"] += gold
            status["hp"] = max(0, status["hp"] - dmg)
            return (
                "⚔️",
                f"{prefix} `{monster}`와(과)의 전투 승리",
                f"{prefix} **{monster}**이(가) 나타났다! {action}. 치열한 승부 끝에 승리했다. (+{exp} EXP, +{gold}G, -{dmg} HP)",
            )
        else:
            exp = random.randint(10, 18)
            dmg = random.randint(12, 25)
            status["exp"] += exp
            status["hp"] = max(0, status["hp"] - dmg)
            return (
                "🏃",
                f"{prefix} `{monster}`에게서 전략적 후퇴",
                f"{prefix} **{monster}**이(가) 나타났다! {action}... 하지만 통하지 않아 일단 도망쳤다. (+{exp} EXP, -{dmg} HP)",
            )

    elif roll < 0.68:
        item = random.choice(ITEMS)
        exp = random.randint(15, 25)
        gold = random.randint(15, 35)
        status["exp"] += exp
        status["gold"] += gold
        if item not in status["inventory"]:
            status["inventory"].append(item)
            extra = f"새 아이템 **[{item}]** 획득!"
        else:
            bonus = 20
            status["gold"] += bonus
            gold += bonus
            extra = f"이미 가진 **[{item}]**을(를) 상점에 팔았다! (+{bonus}G 보너스)"
        return (
            "🎁",
            f"보물상자 발견: {item}",
            f"길가에서 반짝이는 보물상자를 열었다. {extra} (+{exp} EXP, +{gold}G)",
        )

    elif roll < 0.85:
        npc, msg, exp, gold, heal = random.choice(NPCS)
        status["exp"] += exp
        status["gold"] += gold
        status["hp"] = min(status["max_hp"], status["hp"] + heal)
        parts = [f"+{exp} EXP"]
        if gold:
            parts.append(f"+{gold}G")
        if heal:
            parts.append(f"+{heal} HP")
        return (
            "🧙",
            f"NPC 조우: {npc}",
            f"**{npc}**을(를) 마주쳤다! {msg} ({', '.join(parts)})",
        )

    else:
        name, msg, exp, gold, heal = random.choice(PEACEFUL_EVENTS)
        status["exp"] += exp
        status["gold"] += gold
        status["hp"] = min(status["max_hp"], status["hp"] + heal)
        parts = [f"+{exp} EXP"]
        if gold:
            parts.append(f"+{gold}G")
        if heal:
            parts.append(f"+{heal} HP")
        return (
            "🌿",
            name,
            f"{msg} ({', '.join(parts)})",
        )


def check_level_and_hp(status: dict) -> list[str]:
    notes: list[str] = []
    if status["hp"] <= 0:
        status["hp"] = status["max_hp"]
        notes.append("🛏️ 체력이 바닥나 여관에서 푹 쉬고 부활했다! (HP 전회복)")

    while status["exp"] >= status["max_exp"]:
        status["exp"] -= status["max_exp"]
        status["level"] += 1
        status["max_exp"] = int(status["max_exp"] * 1.25)
        status["max_hp"] += 10
        status["hp"] = status["max_hp"]
        notes.append(
            f"🎉 **LEVEL UP!** Lv.{status['level']} ({get_title(status['level'])}) 달성! (최대 HP 증가 & 전회복)"
        )
    return notes


def append_monthly_log(now: datetime, day: int, emoji: str, detail: str, notes: list[str]) -> None:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    log_file = LOGS_DIR / f"{now.strftime('%Y-%m')}.md"
    if not log_file.exists():
        log_file.write_text(f"# 🗺️ {now.strftime('%Y년 %m월')} 랜덤 인카운터 일지\n\n", encoding="utf-8")

    entry = f"- **{now.strftime('%Y-%m-%d')} (Day {day})** {emoji} {detail}\n"
    for note in notes:
        entry += f"  - {note}\n"

    with log_file.open("a", encoding="utf-8") as f:
        f.write(entry)


def build_encounter_section(status: dict, now: datetime) -> str:
    title = get_title(status["level"])
    hp_bar = progress_bar(status["hp"], status["max_hp"])
    exp_bar = progress_bar(status["exp"], status["max_exp"])
    inventory_str = ", ".join(f"`{i}`" for i in status["inventory"][-8:]) if status["inventory"] else "_아직 없음_"

    recent_rows = []
    for log in status["recent_logs"]:
        recent_rows.append(f"| Day {log['day']} | {log['date']} | {log['emoji']} {log['detail']} |")
    recent_table = "\n".join(recent_rows)

    latest = status["recent_logs"][0] if status["recent_logs"] else None
    latest_box = (
        f"> {latest['emoji']} **{latest['date']} (Day {latest['day']})** — {latest['detail']}"
        if latest
        else "> 아직 모험이 시작되지 않았습니다."
    )

    return f"""{START_MARKER}
## 🎲 Daily Random Encounter

| 항목 | 상태 |
| :--- | :--- |
| **칭호** | `Lv.{status['level']}` **{title}** |
| **HP** | `{hp_bar}` {status['hp']} / {status['max_hp']} |
| **EXP** | `{exp_bar}` {status['exp']} / {status['max_exp']} |
| **보유 골드** | 🪙 {status['gold']:,} G |
| **모험 일수** | 📅 Day {status['day']} |
| **수집 아이템 ({len(status['inventory'])}/{len(ITEMS)})** | {inventory_str} |

### ✨ 오늘의 인카운터

{latest_box}

### 📜 최근 모험 기록 (최근 10회)

| 일차 | 날짜 | 인카운터 로그 |
| :---: | :---: | :--- |
{recent_table}

<sub>⏱️ 마지막 업데이트: {now.strftime('%Y-%m-%d %H:%M:%S')} KST · 전체 기록: [`logs/`](./logs)</sub>
{END_MARKER}"""


def update_readme(status: dict, now: datetime) -> None:
    section = build_encounter_section(status, now)
    if README_PATH.exists():
        existing = README_PATH.read_text(encoding="utf-8")
        pattern = re.compile(
            rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}",
            re.DOTALL,
        )
        if pattern.search(existing):
            updated = pattern.sub(section, existing)
        else:
            updated = existing.rstrip() + "\n\n---\n\n" + section + "\n"
    else:
        updated = section + "\n"
    README_PATH.write_text(updated, encoding="utf-8")


def main() -> None:
    now = datetime.now(KST)
    today_str = now.strftime("%Y-%m-%d")
    status = load_status()

    if status.get("last_date") == today_str:
        status["today_count"] = status.get("today_count", 1) + 1
    else:
        status["day"] += 1
        status["last_date"] = today_str
        status["today_count"] = 1

    emoji, short_title, detail = run_encounter(status)
    notes = check_level_and_hp(status)
    full_detail = detail if not notes else f"{detail} / {' '.join(notes)}"

    status["recent_logs"].insert(
        0,
        {
            "day": status["day"],
            "date": today_str,
            "emoji": emoji,
            "detail": full_detail,
        },
    )
    status["recent_logs"] = status["recent_logs"][:10]

    save_status(status)
    append_monthly_log(now, status["day"], emoji, detail, notes)
    update_readme(status, now)

    commit_msg = f"{emoji} [Day {status['day']} #{status['today_count']}] {short_title}"
    COMMIT_MSG_PATH.write_text(commit_msg, encoding="utf-8")
    print(commit_msg)


if __name__ == "__main__":
    main()
