#!/usr/bin/env python3
"""檢查 data/cards.json 與 data/changes.json。用法：python3 scripts/validate.py [舊版 cards.json]"""
import datetime as dt
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
WHO = {"civil", "doctor", "dentist", "tcm", "pharmacist", "cpa", "architect", "teacher",
       "toyota", "benz", "nissan", "luxgen"}
CATS = {"skm", "sogo", "feds", "breeze", "t101", "hanshin", "cpc", "car", "general", "momo", "costco", "dining", "online", "grocery", "cvs", "store", "linepay", "transport",
        "travel", "sub", "insurance", "overseas", "japan"}
NEEDS = {"bank", "switch", "register"}
LEVELS = {"easy", "first", "pay", "unknown"}
errors = []


def err(where, msg):
    errors.append(f"{where}: {msg}")


def is_date(v):
    try:
        return dt.date.fromisoformat(v).isoformat() == v
    except (TypeError, ValueError):
        return False


def num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


data = json.loads((ROOT / "data/cards.json").read_text("utf-8"))
if not is_date(data.get("checkedAt")):
    err("root", "checkedAt 不是日期")
ids = set()
for c in data["cards"]:
    w = c.get("id", "?")
    for k in ("id", "bank", "name", "color", "unit", "url", "src", "checked", "fee", "rules", "tips"):
        if k not in c:
            err(w, f"缺少 {k}")
    if w in ids:
        err(w, "id 重複")
    ids.add(w)
    if not str(c.get("url", "")).startswith("https://"):
        err(w, "url 必須是 https")
    if c.get("src") not in {"official", "media"}:
        err(w, "src 錯誤")
    if not is_date(c.get("checked")):
        err(w, "checked 不是日期")
    if set(c.get("who", [])) - WHO or set(c.get("brand", [])) - CATS:
        err(w, "who 或 brand 代碼錯誤")
    if "income" in c and not num(c["income"]):
        err(w, "income 須為數字（萬元）")
    fee = c.get("fee", {})
    if fee.get("level") not in LEVELS or not fee.get("how"):
        err(w, "fee 錯誤")
    if fee.get("amt") is not None and not num(fee["amt"]):
        err(w, "fee.amt 錯誤")
    for i, r in enumerate(c.get("rules", [])):
        p = f"{w}.rules[{i}]"
        if not r.get("c") or set(r["c"]) - CATS:
            err(p, "用途代碼錯誤")
        if not num(r.get("r")) or not 0 <= r["r"] <= 30:
            err(p, "回饋率須在 0–30")
        if "base" in r and (not num(r["base"]) or r["base"] > r["r"]):
            err(p, "base 錯誤")
        if "cap" in r and "base" not in r:
            err(p, "有 cap 時必須寫 base")
        if set(r.get("who", [])) - WHO or set(r.get("not", [])) - CATS:
            err(p, "who 或 not 代碼錯誤")
        if set(r.get("needs", [])) - NEEDS:
            err(p, "needs 錯誤")
        if not is_date(r.get("until")) or ("from" in r and not is_date(r["from"])):
            err(p, "日期錯誤")
for i, x in enumerate(json.loads((ROOT / "data/changes.json").read_text("utf-8"))):
    if not is_date(x.get("date")) or not x.get("text"):
        err(f"changes[{i}]", "格式錯誤")
    if x.get("card") and x["card"] not in ids:
        err(f"changes[{i}]", "找不到卡片")
if len(sys.argv) > 1:
    old = json.loads(pathlib.Path(sys.argv[1]).read_text("utf-8"))
    lost = {c["id"] for c in old["cards"]} - ids
    if len(lost) > 2:
        err("root", f"一次少了 {len(lost)} 張卡，疑似誤刪：{sorted(lost)}")
if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"OK：{len(ids)} 張卡")
