import json
import re
from collections import defaultdict
from datetime import datetime, timedelta

FILE_PATH = "wildchat_100k.jsonl"

def parse_time(ts):
    if ts is None:
        return None
    ts = str(ts).strip()

    try:
        if ts.endswith("Z"):
            ts = ts.replace("Z", "+00:00")
        return datetime.fromisoformat(ts)
    except:
        pass

    try:
        num = float(ts)
        if num > 1e12:
            num = num / 1000
        return datetime.utcfromtimestamp(num)
    except:
        return None

def count_words(text):
    if not text:
        return 0
    text = str(text)
    words = re.findall(r"\S+", text)
    return len(words)

def get_first_prompt_text(x):
    """
    尽量稳地提取首条用户 prompt
    优先尝试 conversation[0].content
    """
    conv = x.get("conversation")

    if isinstance(conv, list) and len(conv) > 0:
        first_msg = conv[0]
        if isinstance(first_msg, dict):
            content = first_msg.get("content")
            if isinstance(content, str):
                return content

    return ""

records = []
bad = 0

with open(FILE_PATH, "r", encoding="utf-8") as f:
    for line in f:
        try:
            x = json.loads(line)
            records.append(x)
        except:
            bad += 1

print(f"总记录数: {len(records)}, 解析失败: {bad}")

# 先按 user 聚合
user_events = defaultdict(list)

for x in records:
    user_id = x.get("hashed_ip")
    ts = parse_time(x.get("timestamp"))
    turn = x.get("turn")
    first_prompt = get_first_prompt_text(x)

    if user_id is None or ts is None:
        continue

    user_events[user_id].append({
        "ts": ts,
        "date": ts.date(),
        "turn": turn,
        "first_prompt": first_prompt,
        "word_count": count_words(first_prompt)
    })

print(f"可用匿名用户数: {len(user_events)}")

# 分桶统计
bucket_stats = {
    "短(<=20词)": {"users": 0, "activated": 0, "core_used": 0, "retained_d1": 0},
    "中(21-100词)": {"users": 0, "activated": 0, "core_used": 0, "retained_d1": 0},
    "长(>100词)": {"users": 0, "activated": 0, "core_used": 0, "retained_d1": 0},
}

def get_bucket(word_count):
    if word_count <= 20:
        return "短(<=20词)"
    elif word_count <= 100:
        return "中(21-100词)"
    else:
        return "长(>100词)"

for user_id, events in user_events.items():
    events.sort(key=lambda e: e["ts"])

    first_event = events[0]
    first_day = first_event["date"]
    first_day_events = [e for e in events if e["date"] == first_day]

    # 用用户第一次记录里的首 Prompt 分桶
    wc = first_event["word_count"]
    bucket = get_bucket(wc)

    bucket_stats[bucket]["users"] += 1

    # 激活：首日 turn >= 2
    if any((e["turn"] is not None and e["turn"] >= 2) for e in first_day_events):
        bucket_stats[bucket]["activated"] += 1

    # 核心使用：首日 turn >= 3
    if any((e["turn"] is not None and e["turn"] >= 3) for e in first_day_events):
        bucket_stats[bucket]["core_used"] += 1

    # 次日留存：次日还有记录
    day1 = first_day + timedelta(days=1)
    if any(e["date"] == day1 for e in events):
        bucket_stats[bucket]["retained_d1"] += 1

def pct(a, b):
    return round(a / b * 100, 2) if b else 0.0

print("\n===== Prompt 分桶结果 =====")
for bucket, s in bucket_stats.items():
    users = s["users"]
    activated = s["activated"]
    core_used = s["core_used"]
    retained_d1 = s["retained_d1"]

    print(f"\n[{bucket}]")
    print(f"用户数 = {users}")
    print(f"激活人数 = {activated}，激活率 = {pct(activated, users)}%")
    print(f"核心使用人数 = {core_used}，核心使用率 = {pct(core_used, users)}%")
    print(f"次日留存人数 = {retained_d1}，次日留存率 = {pct(retained_d1, users)}%")