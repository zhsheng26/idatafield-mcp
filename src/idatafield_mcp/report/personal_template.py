"""个人账户数据分析 HTML 报告模板（离线 ECharts）。"""
from __future__ import annotations

import json

from jinja2 import Template

_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{ title }}</title>
<style>
:root{--bg:#f4f6fb;--card:#fff;--ink:#1a2233;--sub:#6b7688;--line:#e6eaf2;--brand:#2563eb;--brand2:#0ea5e9;--shadow:0 1px 3px rgba(16,24,40,.06),0 8px 24px rgba(16,24,40,.06)}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:"PingFang SC","Microsoft YaHei","Segoe UI",system-ui,sans-serif;background:var(--bg);color:var(--ink);line-height:1.65}
.wrap{max-width:1100px;margin:0 auto;padding:0 20px 60px}
.hero{background:linear-gradient(135deg,#0f766e,#0891b2 55%,#2563eb);color:#fff;padding:48px 40px;border-radius:0 0 28px 28px;margin-bottom:26px;box-shadow:0 12px 40px rgba(8,145,178,.25)}
.hero h1{font-size:28px;font-weight:800;margin-bottom:8px}.hero .meta{font-size:14px;opacity:.92}
.hero .tag{display:inline-block;background:rgba(255,255,255,.18);padding:3px 12px;border-radius:999px;font-size:12px;margin-top:14px}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:24px}
.kpi{background:var(--card);border-radius:14px;padding:18px 20px;box-shadow:var(--shadow);border:1px solid var(--line);border-left:4px solid var(--brand)}
.kpi:nth-child(2){border-left-color:#0891b2}.kpi:nth-child(3){border-left-color:#10b981}.kpi:nth-child(4){border-left-color:#8b5cf6}
.kpi .v{font-size:26px;font-weight:800}.kpi .l{font-size:12.5px;color:var(--sub);margin-top:2px}
.section{background:var(--card);border-radius:16px;padding:24px 26px;margin-bottom:22px;box-shadow:var(--shadow);border:1px solid var(--line)}
.section h2{font-size:18px;font-weight:700;margin-bottom:6px;display:flex;align-items:center;gap:10px}
.section h2::before{content:"";width:5px;height:18px;border-radius:3px;background:linear-gradient(var(--brand),#0891b2)}
.section .desc{font-size:13px;color:var(--sub);margin-bottom:16px}
.insights{list-style:none;counter-reset:i}
.insights li{counter-increment:i;position:relative;padding:11px 14px 11px 46px;margin-bottom:9px;background:#f8fafc;border-radius:10px;font-size:14px;border:1px solid var(--line)}
.insights li::before{content:counter(i);position:absolute;left:12px;top:11px;width:24px;height:24px;background:linear-gradient(135deg,#0891b2,var(--brand));color:#fff;border-radius:7px;font-size:12px;font-weight:700;display:flex;align-items:center;justify-content:center}
.chart{width:100%;height:320px}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{padding:10px 12px;text-align:left;border-bottom:1px solid var(--line)}
th{background:#f8fafc;color:var(--sub);font-weight:600;font-size:12px}
td.num{text-align:right;font-variant-numeric:tabular-nums;font-weight:600}
.info{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.info div{background:#f8fafc;border:1px solid var(--line);border-radius:10px;padding:12px 14px;font-size:13.5px}
.info b{color:var(--sub);font-weight:600;margin-right:8px}
.footer{text-align:center;color:var(--sub);font-size:12.5px;margin-top:26px;line-height:1.9}
.note{background:#f8fafc;border:1px solid var(--line);border-radius:10px;padding:12px 14px;color:var(--sub);font-size:13px}
@media(max-width:820px){.kpis{grid-template-columns:repeat(2,1fr)}.info{grid-template-columns:1fr}}
</style></head><body>
<div class="hero"><h1>{{ title }}</h1>
<div class="meta">账户：{{ username }} · 报告生成时间 {{ generatedAt }}</div>
<span class="tag">idatafield 个人数据分析</span></div>
<div class="wrap">
<div class="kpis">{% for k in kpis %}<div class="kpi"><div class="v">{{ k.value }}</div><div class="l">{{ k.label }}</div></div>{% endfor %}</div>
<div class="section"><h2>账户洞察</h2><div class="desc">基于个人交易、用量与账户信息自动归纳</div>
<ol class="insights">{% for i in insights %}<li>{{ i }}</li>{% endfor %}</ol></div>
<div class="section"><h2>交易概览</h2><div class="desc">本月与上月订单额、分成额对比</div>
<div id="c_tx" class="chart"></div></div>
{% if buy_rows or sell_rows %}
<div class="section"><h2>订单明细</h2><div class="desc">采购与供应订单</div>
{% if buy_rows %}<h3 style="font-size:14px;margin-bottom:8px">采购订单</h3>
<table><thead><tr><th>产品</th><th>供方</th><th>金额</th><th>状态</th><th>时间</th></tr></thead><tbody>
{% for r in buy_rows %}<tr><td>{{ r.productName }}</td><td>{{ r.providerName }}</td><td class="num">{{ r.amount }}</td><td>{{ r.status }}</td><td>{{ r.time }}</td></tr>{% endfor %}
</tbody></table>{% endif %}
{% if sell_rows %}<h3 style="font-size:14px;margin:16px 0 8px">供应订单</h3>
<table><thead><tr><th>产品</th><th>买方</th><th>金额</th><th>状态</th><th>时间</th></tr></thead><tbody>
{% for r in sell_rows %}<tr><td>{{ r.productName }}</td><td>{{ r.providerName }}</td><td class="num">{{ r.amount }}</td><td>{{ r.status }}</td><td>{{ r.time }}</td></tr>{% endfor %}
</tbody></table>{% endif %}
</div>{% endif %}
<div class="section"><h2>用量明细</h2><div class="desc">累计用量与高频产品</div>
{% if usage_rows %}<table><thead><tr><th>产品</th><th>用量</th><th>时间</th></tr></thead><tbody>
{% for r in usage_rows %}<tr><td>{{ r.productName }}</td><td class="num">{{ r.count }}</td><td>{{ r.time }}</td></tr>{% endfor %}</tbody></table>
{% else %}<div class="note">暂无用量记录。</div>{% endif %}</div>
<div class="section"><h2>账户与空间</h2><div class="desc">开票/收款信息与数据空间</div>
<div class="info">
<div><b>开票抬头</b>{{ invoice_head }}</div><div><b>税号</b>{{ tax_no }}</div>
<div><b>收款账户</b>{{ pay_account }}</div><div><b>开户行</b>{{ pay_bank }}</div>
<div><b>已加入空间</b>{{ joined }}</div><div><b>已管理空间</b>{{ managed }}</div>
<div><b>消息数</b>{{ messages }}</div><div><b>数据说明</b>{{ data_note }}</div>
</div></div>
<div class="footer">本报告由 idatafield-mcp 自动生成 · 数据截至 {{ generatedAt }}<br>个人数据接口受账户权限与业务数据影响，空数据属正常情况。</div>
</div>
<script>{{ echarts_js }}</script>
<script>
const TX = {{ tx_json }};
const c = echarts.init(document.getElementById('c_tx'));
c.setOption({color:['#2563eb','#0891b2'],tooltip:{trigger:'axis'},legend:{bottom:0},
  grid:{left:60,right:30,top:30,bottom:50},
  xAxis:{type:'category',data:['本月','上月']},
  yAxis:{type:'value',splitLine:{lineStyle:{color:'#eef2f7'}}},
  series:[{name:'订单额',type:'bar',barWidth:'35%',data:[TX.curAmount,TX.lastAmount],itemStyle:{borderRadius:[6,6,0,0]},label:{show:true,position:'top'}},
          {name:'分成额',type:'bar',barWidth:'35%',data:[TX.curShare,TX.lastShare],itemStyle:{borderRadius:[6,6,0,0]},label:{show:true,position:'top'}}]});
window.addEventListener('resize',()=>c.resize());
</script></body></html>"""


def render_personal_html(a: dict, title: str, echarts_js: str) -> str:
    m = a.get("metrics") or {}
    tx = a.get("transaction") or {}
    cur = tx.get("currentMonth") or {}
    last = tx.get("lastMonth") or {}
    acct = a.get("account") or {}
    head = acct.get("invoiceHead") or {}
    pay = acct.get("paymentAccount") or {}
    prof = a.get("profile") or {}
    kpis = [
        {"label": "本月订单额（元）", "value": f"{float(m.get('orderAmountThisMonth') or 0):,.2f}"},
        {"label": "本月分成额（元）", "value": f"{float(m.get('shareAmountThisMonth') or 0):,.2f}"},
        {"label": "订单数（买/卖）", "value": f"{m.get('buyOrderCount') if m.get('buyOrderCount') is not None else '-'} / {m.get('sellOrderCount') if m.get('sellOrderCount') is not None else '-'}"},
        {"label": "用量记录", "value": m.get("usageRecordCount") if m.get("usageRecordCount") is not None else "-"},
    ]
    buy_rows = [{"productName": r.get("productName") or "-", "providerName": r.get("providerName") or "-",
                 "amount": r.get("orderAmount") or r.get("amount") or "-", "status": r.get("orderStatus") or r.get("status") or "-",
                 "time": r.get("createTime") or r.get("orderTime") or "-"}
                for r in (a.get("orders", {}).get("buy", {}).get("records") or [])][:20]
    sell_rows = [{"productName": r.get("productName") or "-", "providerName": r.get("buyerName") or "-",
                  "amount": r.get("orderAmount") or r.get("amount") or "-", "status": r.get("orderStatus") or r.get("status") or "-",
                  "time": r.get("createTime") or r.get("orderTime") or "-"}
                 for r in (a.get("orders", {}).get("sell", {}).get("records") or [])][:20]
    usage_rows = [{"productName": r.get("productName") or "-", "count": r.get("useCount") or r.get("count") or 1,
                   "time": r.get("useTime") or r.get("createTime") or "-"}
                  for r in (a.get("usage", {}).get("records") or [])][:20]
    ctx = {
        "title": title, "generatedAt": a.get("generatedAt", ""),
        "username": prof.get("userName") or "-",
        "kpis": kpis, "insights": a.get("insights") or [],
        "buy_rows": buy_rows, "sell_rows": sell_rows, "usage_rows": usage_rows,
        "invoice_head": head.get("headName") or "未配置", "tax_no": head.get("taxNumber") or "未配置",
        "pay_account": pay.get("accountName") or "未配置", "pay_bank": pay.get("bank") or "未配置",
        "joined": m.get("joinedSpaceCount") if m.get("joinedSpaceCount") is not None else 0,
        "managed": m.get("managedSpaceCount") if m.get("managedSpaceCount") is not None else 0,
        "messages": m.get("messageCount") if m.get("messageCount") is not None else 0,
        "data_note": "接口受限或暂无业务数据" if m.get("buyOrderCount") is None else "正常",
        "tx_json": json.dumps({"curAmount": float(cur.get("orderAmount") or 0),
                               "lastAmount": float(last.get("orderAmount") or 0),
                               "curShare": float(cur.get("shareAmount") or 0),
                               "lastShare": float(last.get("shareAmount") or 0)}, ensure_ascii=False),
        "echarts_js": echarts_js,
    }
    return Template(_TEMPLATE).render(**ctx)
