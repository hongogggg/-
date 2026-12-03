#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
结算记录 -> 品牌表 匹配与计算骨架

用途：把平台导出的任务结算记录（Excel）逐单匹配到品牌在线表（多子表）的具体行，
      算出达人佣金 / 结算返点金额 / 返点金额，输出可直接写入在线表格的结果。

用法：
    python settlement_matcher.py --excel 结算记录.xlsx --brand brand_sheets.json \
        --brand-key 品牌关键词 --out matched.json

brand_sheets.json 格式（由在线表格导出后组装）：
    { "<sheet_id>": {"name": "子表名", "rows": [["表头1","表头2",...], ["值",...], ...]}, ... }

只读，不修改任何原始文件。
"""
import argparse
import collections
import json
import re

# ---------- 列名别名：各子表表头写法不统一，全部兼容 ----------
COL_ALIASES = {
    "name": ["达人id", "达人名称", "达人"],
    "sku": ["货号"],
    "amount": ["下单金额", "下单 金额"],
    "price": ["最终合作价", "合作最终价", "合作价"],
    "rebate": ["返点金额", "返点"],
    "batch": ["档期批次", "批次"],
}
TAX_RATE = 0.94  # 扣 6% 税费后的实返系数


def norm(x):
    """归一化：去空白 + 去首尾下划线（_达人A_ 与 达人A 视为同一人）。"""
    return re.sub(r"\s+", "", str(x or "")).strip().strip("_")


def num(x):
    """容错取数，取不到返回 None。"""
    try:
        return float(str(x).replace(",", "").replace("，", ""))
    except Exception:
        return None


def col_index(hdr, key):
    """按别名找列号，找不到返回 -1。"""
    for alias in COL_ALIASES.get(key, []):
        a = norm(alias)
        for i, h in enumerate(hdr):
            if norm(h) == a:
                return i
    return -1


def extract_sku(task):
    """从任务名里抠货号，如 XXX-YE6B000836A（11月第三批）-> YE6B000836A。"""
    m = re.findall(r"YE[A-Z0-9\-]+", str(task or ""))
    return norm(m[0]) if m else ""


def batch_hint(task):
    """从任务名识别批次关键词，返回应优先匹配的子表名候选。

    坑：任务名里的批次可能是中文数字（十月第三批），也可能阿拉伯数字（10月第三批），
        两种都要认，否则大批单会落进歧义池。
    """
    text = str(task or "")
    pairs = [
        (("10月最后一批", "十月最后一批"), ["十月最后一批"]),
        (("10月第三批", "十月第三批"), ["十月第三批"]),
        (("10月第二批", "十月第二批"), ["十月第二批"]),
        (("10月第一批", "十月第一批"), ["十月第一批"]),
        (("11月第四批", "十一月第四批", "11月W4", "十一月W4"), ["十一月W4", "十一月第四批"]),
        (("11月第三批", "十一月第三批"), ["十一月第三批"]),
        (("11月第二批", "十一月第二批"), ["十一月第二批"]),
        (("11月第一批", "十一月第一批"), ["十一月第一批"]),
        (("12月W3", "十二月W3"), ["十二月W3"]),
        (("9月",), ["9月结算"]),
    ]
    for keys, hints in pairs:
        if any(k in text for k in keys):
            return hints
    return []


def load_excel(path, brand_key, sheet_name=None):
    """读取结算记录，筛出目标品牌的单。返回 [{row, name, task, amount, task_id}]。"""
    import openpyxl

    wb = openpyxl.load_workbook(path, read_only=True, data_only=False)
    ws = wb[sheet_name] if sheet_name else wb.worksheets[0]
    out = []
    for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if not row or not row[0]:
            continue
        joined = " ".join(str(c) for c in row if c is not None)
        if brand_key and brand_key not in joined:
            continue
        out.append({
            "row": i,
            "name": norm(row[0]),
            "task_id": str(row[1] or ""),
            "task": str(row[2] or ""),
            "amount": num(row[4]),
        })
    wb.close()
    return out


def build_index(brand):
    """按 达人名 建索引，指向具体子表行。"""
    index = collections.defaultdict(list)
    for sid, sh in brand.items():
        rows = sh.get("rows") or []
        if not rows:
            continue
        hdr = rows[0]
        ci = {k: col_index(hdr, k) for k in COL_ALIASES}
        for ridx, row in enumerate(rows[1:], start=1):
            if not row:
                continue
            name = norm(row[ci["name"]]) if ci["name"] >= 0 and ci["name"] < len(row) else ""
            if not name:
                continue
            rec = {
                "sheet_id": sid, "sheet": sh.get("name", sid), "row_idx": ridx,
                "name": name, "sku": "", "amount": None, "price": None, "rebate": None,
            }
            for key in ("sku", "amount", "price", "rebate"):
                k = ci[key]
                if k >= 0 and k < len(row):
                    rec[key] = norm(row[k]) if key == "sku" else num(row[k])
            index[name].append(rec)
    return index


def match_one(item, index):
    """单笔匹配：先按批次缩小子表范围，再依次用 sku / 金额 收敛。

    返回 (命中行, 匹配类型, 候选行列表)。命中为 None 时，候选列表用于人工定夺。
    """
    cands = index.get(item["name"], [])
    if not cands:
        return None, "NO_NAME", []
    hints = batch_hint(item["task"])
    preferred = [r for r in cands if any(h in r["sheet"] for h in hints)] if hints else []
    pool = preferred or cands
    sku = extract_sku(item["task"])
    if sku:
        exact = [r for r in pool if r["sku"] == sku]
        if exact:
            pool = exact
    if item["amount"] is not None:
        same = [r for r in pool if r["amount"] is not None and abs(r["amount"] - item["amount"]) < 0.01]
        if same:
            pool = same
    prices = sorted({r["price"] for r in pool if r["price"] is not None})
    if len(prices) == 1:
        return next(r for r in pool if r["price"] == prices[0]), ("batch_" if preferred else "") + "unique", pool
    if len(pool) == 1:
        return pool[0], "single", pool
    # 收不敛时不硬猜：把候选全部带走，交给人工定夺
    return None, "AMBIGUOUS:%d" % len(pool), pool


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--excel", required=True, help="结算记录 Excel 路径")
    ap.add_argument("--brand", required=True, help="品牌子表 JSON 路径")
    ap.add_argument("--brand-key", default="", help="品牌关键词，用于筛单")
    ap.add_argument("--sheet-name", default=None, help="Excel 子表名，默认第一个")
    ap.add_argument("--out", required=True, help="输出 JSON 路径")
    args = ap.parse_args()

    brand = json.load(open(args.brand, encoding="utf-8"))
    items = load_excel(args.excel, args.brand_key, args.sheet_name)
    index = build_index(brand)

    results, stats = [], collections.Counter()
    for it in items:
        rec, kind, pool = match_one(it, index)
        stats[kind] += 1
        price = rec["price"] if rec else None
        settle = round(it["amount"] - price, 2) if (rec and price is not None and it["amount"] is not None) else None
        rebate = round(settle * TAX_RATE, 2) if settle is not None else None
        results.append({**it, "match": rec, "match_kind": kind,
                        "candidates": [{"sheet": c["sheet"], "row_idx": c["row_idx"],
                                        "sku": c["sku"], "price": c["price"]} for c in pool],
                        "final_price": price, "settle_rebate": settle, "rebate": rebate})

    json.dump(results, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("总单数 %d" % len(results))
    for k, v in stats.most_common():
        print("  %-24s %d" % (k, v))
    miss = [r for r in results if not r["match"]]
    if miss:
        print("!! 未匹配 %d 单，请人工核对（候选已写入输出 JSON 的 candidates 字段）：" % len(miss))
        for r in miss[:20]:
            cand = " | ".join("%s#%s价%s" % (c["sheet"], c["row_idx"], c["price"]) for c in r["candidates"][:4])
            print("   row=%s %s | %s" % (r["row"], r["name"], r["task"][:36]))
            if cand:
                print("        候选: %s" % cand)


if __name__ == "__main__":
    main()
