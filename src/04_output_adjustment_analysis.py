import json
from collections import defaultdict
from datetime import datetime, timedelta

FILE_PATH = "wildchat_100k.jsonl"

DISSATISFACTION_KEYWORDS = [
    "不对",
    "不是这个意思",
    "你理解错了",
    "错了",
    "不行",
    "乱写",
    "没回答",
    "答非所问",
    "wrong",
    "that's not right",
    "not what i mean",
    "you misunderstood",
    "you are wrong",
    "this is incorrect",
    "didn't answer",
    "off topic",
]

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

def text_contains_dissatisfaction(text):
    if not text:
        return False
    text = str(text).lower()
    return any(k.lower() in text for k in DISSATISFACTION_KEYWORDS)

def get_conversation(x):
    conv = x.get("conversation")
    return conv if isinstance(conv, list) else []

def has_dissatisfaction_signal(conv):
    """
    逻辑：
    只要出现 assistant 后面紧跟 user，
    且这个 user 文本里含有不满意关键词，就记为 True
    """
    if not isinstance(conv, list) or len(conv) < 2:
        return False

    for i in range(1, len(conv)):
        prev_msg = conv[i - 1]
        curr_msg = conv[i]

        if not isinstance(prev_msg, dict) or not isinstance(curr_msg, dict):
            continue

        prev_role = str(prev_msg.get("role", "")).lower()
        curr_role = str(curr_msg.get("role", "")).lower()
        curr_content = curr_msg.get("content", "")

        if prev_role == "assistant" and curr_role == "user":
            if text_contains_dissatisfaction(curr_content):
                return True

    return False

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

user_events = defaultdict(list)

for x in records:
    user_id = x.get("hashed_ip")
    ts = parse_time(x.get("timestamp"))
    conv = get_conversation(x)
    dissatisfaction = has_dissatisfaction_signal(conv)

    if user_id is None or ts is None:
        continue

    user_events[user_id].append({
        "ts": ts,
        "date": ts.date(),
        "dissatisfaction": dissatisfaction
    })

print(f"可用匿名用户数: {len(user_events)}")

with_signal_users = 0
with_signal_retained = 0

without_signal_users = 0
without_signal_retained = 0

for user_id, events in user_events.items():
    events.sort(key=lambda e: e["ts"])

    first_day = events[0]["date"]
    first_day_events = [e for e in events if e["date"] == first_day]

    has_signal_on_first_day = any(e["dissatisfaction"] for e in first_day_events)

    day1 = first_day + timedelta(days=1)
    retained_d1 = any(e["date"] == day1 for e in events)

    if has_signal_on_first_day:
        with_signal_users += 1
        if retained_d1:
            with_signal_retained += 1
    else:
        without_signal_users += 1
        if retained_d1:
            without_signal_retained += 1

def pct(a, b):
    return round(a / b * 100, 2) if b else 0.0

print("\n===== 不满意信号分析结果 =====")
print(f"有不满意信号用户数 = {with_signal_users}")
print(f"有不满意信号用户次日留存人数 = {with_signal_retained}")
print(f"有不满意信号用户次日留存率 = {pct(with_signal_retained, with_signal_users)}%")

print()

print(f"无不满意信号用户数 = {without_signal_users}")
print(f"无不满意信号用户次日留存人数 = {without_signal_retained}")
print(f"无不满意信号用户次日留存率 = {pct(without_signal_retained, without_signal_users)}%")

gap = pct(without_signal_retained, without_signal_users) - pct(with_signal_retained, with_signal_users)
print(f"\n次日留存率差值（无信号 - 有信号） = {round(gap, 2)} 个百分点")