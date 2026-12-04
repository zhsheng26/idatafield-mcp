"""个人账户数据分析：交易概览、订单、用量、账户信息、空间与消息。"""
from __future__ import annotations

import collections
from datetime import datetime

from . import account
from .client import ApiClient


def _safe(fn, default):
    try:
        return fn()
    except Exception as e:
        return {"_error": str(e)} if isinstance(default, dict) else default


def _num(v):
    try:
        return float(v or 0)
    except (TypeError, ValueError):
        return 0.0


def _pct(cur, prev):
    if prev == 0:
        return None
    return round((cur - prev) / prev * 100, 1)


def build_personal_analysis(client: ApiClient) -> dict:
    prof = _safe(lambda: account.get_profile(client), {})
    tx = _safe(lambda: account.transaction_summary(client), {})
    buy = _safe(lambda: account.list_orders(client, flag=0, page_size=100), {})
    sell = _safe(lambda: account.list_orders(client, flag=1, page_size=100), {})
    usage = _safe(lambda: account.usage_details(client, page_size=100), {})
    acct = _safe(lambda: account.account_summary(client), {})
    spaces = _safe(lambda: account.my_spaces(client, page_size=100), {})
    managed = _safe(lambda: account.my_spaces(client, managed=True, page_size=100), {})
    msgs = _safe(lambda: account.my_messages(client), {})

    cur = tx.get("currentMonth") or {}
    last = tx.get("lastMonth") or {}
    cur_amount = _num(cur.get("orderAmount"))
    last_amount = _num(last.get("orderAmount"))
    cur_share = _num(cur.get("shareAmount"))
    last_share = _num(last.get("shareAmount"))

    buy_recs = buy.get("records") or []
    sell_recs = sell.get("records") or []
    usage_recs = usage.get("records") or []

    # 订单状态分布（若字段存在）
    def status_dist(recs):
        c = collections.Counter()
        for r in recs:
            c[str(r.get("orderStatus") or r.get("status") or "未知")] += 1
        return [{"name": k, "value": v} for k, v in c.items()]

    # 用量按产品汇总
    use_by_product = collections.Counter()
    for r in usage_recs:
        key = r.get("productName") or r.get("productId") or "未知产品"
        use_by_product[str(key)] += int(_num(r.get("useCount") or r.get("count") or 1))
    top_usage = [{"name": k, "value": v} for k, v in use_by_product.most_common(10)]

    acct_head = acct.get("invoiceHead") or {}
    acct_pay = acct.get("paymentAccount") or {}
    invoice_ready = bool(acct_head.get("headName") or acct_head.get("taxNumber"))
    pay_ready = bool(acct_pay.get("accountName") or acct_pay.get("bankAccount"))

    metrics = {
        "orderAmountThisMonth": cur_amount,
        "orderAmountLastMonth": last_amount,
        "orderAmountMoM": _pct(cur_amount, last_amount),
        "shareAmountThisMonth": cur_share,
        "shareAmountLastMonth": last_share,
        "orderSuccessCount": cur.get("orderSuccessCount"),
        "buyOrderCount": len(buy_recs) if "_error" not in buy else None,
        "sellOrderCount": len(sell_recs) if "_error" not in sell else None,
        "usageRecordCount": len(usage_recs) if "_error" not in usage else None,
        "joinedSpaceCount": spaces.get("total"),
        "managedSpaceCount": managed.get("total"),
        "messageCount": msgs.get("total"),
        "invoiceReady": invoice_ready,
        "paymentReady": pay_ready,
    }

    insights = []
    identity = prof.get("userName") or prof.get("tel") or "当前用户"
    insights.append(f"当前身份：{identity}（{'企业/机构' if prof.get('mainOrg') else '个人账户'}）。")
    if metrics["orderAmountMoM"] is None:
        insights.append(f"本月订单额 {cur_amount:,.2f} 元，上月 {last_amount:,.2f} 元（无可比基数）。")
    else:
        trend = "上升" if metrics["orderAmountMoM"] >= 0 else "下降"
        insights.append(f"本月订单额 {cur_amount:,.2f} 元，环比{trend} {abs(metrics['orderAmountMoM'])}%。")
    if metrics["buyOrderCount"] is None:
        insights.append("订单明细暂不可用（账户可能未注册主体或接口受限）。")
    else:
        insights.append(f"当前采购订单 {metrics['buyOrderCount']} 笔、供应订单 {metrics['sellOrderCount'] or 0} 笔。")
    if metrics["usageRecordCount"] is not None:
        insights.append(f"用量记录 {metrics['usageRecordCount']} 条" +
                        (f"，主要用于「{top_usage[0]['name']}」。" if top_usage else "。"))
    insights.append(f"已加入数据空间 {metrics['joinedSpaceCount'] or 0} 个、管理 {metrics['managedSpaceCount'] or 0} 个。")
    insights.append(f"账户资料完整度：开票抬头{'已配置' if invoice_ready else '未配置'}，收款账户{'已配置' if pay_ready else '未配置'}。")
    if metrics["messageCount"] is not None:
        insights.append(f"消息中心共 {metrics['messageCount']} 条。")

    return {
        "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "profile": {k: prof.get(k) for k in ("userName", "nickName", "tel", "mainOrg", "createTime", "id")},
        "metrics": metrics,
        "transaction": {"currentMonth": cur, "lastMonth": last},
        "orders": {"buy": buy, "sell": sell, "buyStatus": status_dist(buy_recs),
                   "sellStatus": status_dist(sell_recs)},
        "usage": {"total": usage.get("total"), "records": usage_recs, "topProducts": top_usage},
        "account": acct,
        "spaces": {"joined": spaces, "managed": managed},
        "messages": msgs,
        "insights": insights,
    }
