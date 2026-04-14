import json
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

    # 兼容时间戳秒 / 毫秒
    try:
        num = float(ts)
        if num > 1e12:
            num = num / 1000
        return datetime.utcfromtimestamp(num)
    except:
        return None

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

# 先看字段
if records:
    print("字段名示例:", list(records[0].keys()))
    print("第一条样本:")
    print(json.dumps(records[0], ensure_ascii=False)[:1500])

# ========= 第一步：先理解 turn 分布 =========
turn_dist = defaultdict(int)
for x in records:
    turn = x.get("turn")
    turn_dist[turn] += 1

print("\nturn 分布前20项:")
for k in sorted(turn_dist, key=lambda v: (v is None, v))[:20]:
    print(k, turn_dist[k])

# ========= 第二步：按 hashed_ip 聚合 =========
user_events = defaultdict(list)

for x in records:
    user_id = x.get("hashed_ip")
    ts = parse_time(x.get("timestamp"))
    turn = x.get("turn")

    if user_id is None or ts is None:
        continue

    user_events[user_id].append({
        "ts": ts,
        "date": ts.date(),
        "turn": turn
    })

print(f"\n可用匿名用户数: {len(user_events)}")

# ========= 第三步：计算漏斗 =========
visited = 0
activated = 0
core_used = 0
retained_d1 = 0

for user_id, events in user_events.items():
    events.sort(key=lambda e: e["ts"])

    first_day = events[0]["date"]
    first_day_events = [e for e in events if e["date"] == first_day]

    visited += 1

    # 激活：首日出现 turn >= 1
    if any((e["turn"] is not None and e["turn"] >= 2) for e in first_day_events):
        activated += 1

    # 核心使用：首日出现 turn >= 3
    if any((e["turn"] is not None and e["turn"] >= 3) for e in first_day_events):
        core_used += 1

    # 次日留存：次日还有任何记录
    day1 = first_day + timedelta(days=1)
    if any(e["date"] == day1 for e in events):
        retained_d1 += 1

print("\n===== 漏斗结果 =====")
print("首次访问人数 step1 =", visited)
print("激活人数 step2 =", activated)
print("核心使用人数 step3 =", core_used)
print("次日留存人数 step4 =", retained_d1)

def pct(a, b):
    return round(a / b * 100, 2) if b else 0

print("\n===== 转化率 =====")
print("访问->激活 =", pct(activated, visited), "%")
print("激活->核心使用 =", pct(core_used, activated), "%")
print("核心使用->次日留存 =", pct(retained_d1, core_used), "%")
print("访问->次日留存 =", pct(retained_d1, visited), "%")