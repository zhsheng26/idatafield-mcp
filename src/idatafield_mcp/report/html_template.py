"""美观的单文件 HTML 运营报告模板（内联 ECharts，离线可用）。"""
from __future__ import annotations

import json

from jinja2 import Template

_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{ title }}</title>
<style>
:root{
  --bg:#f4f6fb; --card:#ffffff; --ink:#1a2233; --sub:#6b7688;
  --line:#e6eaf2; --brand:#2563eb; --brand2:#0ea5e9; --accent:#10b981;
  --warn:#f59e0b; --violet:#8b5cf6; --rose:#f43f5e;
  --shadow:0 1px 3px rgba(16,24,40,.06),0 8px 24px rgba(16,24,40,.06);
}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:"PingFang SC","Microsoft YaHei","Segoe UI",system-ui,sans-serif;
  background:var(--bg);color:var(--ink);line-height:1.6;-webkit-font-smoothing:antialiased}
.wrap{max-width:1200px;margin:0 auto;padding:0 20px 60px}
.hero{background:linear-gradient(135deg,#1e3a8a 0%,#2563eb 45%,#0ea5e9 100%);
  color:#fff;padding:48px 40px;border-radius:0 0 28px 28px;margin-bottom:28px;
  box-shadow:0 12px 40px rgba(37,99,235,.25)}
.hero h1{font-size:30px;font-weight:800;letter-spacing:.5px;margin-bottom:10px}
.hero .meta{font-size:14px;opacity:.9}
.hero .tag{display:inline-block;background:rgba(255,255,255,.18);padding:3px 12px;
  border-radius:999px;font-size:12px;margin-top:14px;backdrop-filter:blur(4px)}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:28px}
.kpi{background:var(--card);border-radius:16px;padding:20px 22px;box-shadow:var(--shadow);
  border:1px solid var(--line);position:relative;overflow:hidden}
.kpi::before{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;background:var(--brand)}
.kpi:nth-child(2)::before{background:var(--brand2)}
.kpi:nth-child(3)::before{background:var(--accent)}
.kpi:nth-child(4)::before{background:var(--violet)}
.kpi:nth-child(5)::before{background:var(--warn)}
.kpi:nth-child(6)::before{background:var(--rose)}
.kpi:nth-child(7)::before{background:var(--brand2)}
.kpi:nth-child(8)::before{background:var(--accent)}
.kpi .v{font-size:30px;font-weight:800;color:var(--ink);line-height:1.2}
.kpi .l{font-size:13px;color:var(--sub);margin-top:4px}
.section{background:var(--card);border-radius:18px;padding:26px 28px;margin-bottom:24px;
  box-shadow:var(--shadow);border:1px solid var(--line)}
.section h2{font-size:19px;font-weight:700;margin-bottom:6px;display:flex;align-items:center;gap:10px}
.section h2::before{content:"";width:5px;height:20px;border-radius:3px;
  background:linear-gradient(var(--brand),var(--brand2))}
.section .desc{font-size:13px;color:var(--sub);margin-bottom:18px}
.insights{list-style:none;counter-reset:i}
.insights li{counter-increment:i;position:relative;padding:12px 16px 12px 52px;margin-bottom:10px;
  background:#f8fafc;border-radius:12px;font-size:14.5px;border:1px solid var(--line)}
.insights li::before{content:counter(i);position:absolute;left:14px;top:12px;width:26px;height:26px;
  background:linear-gradient(135deg,var(--brand),var(--brand2));color:#fff;border-radius:8px;
  font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:24px}
.chart{width:100%;height:340px}
.chart.tall{height:400px}
table{width:100%;border-collapse:collapse;font-size:13.5px}
th,td{padding:11px 12px;text-align:left;border-bottom:1px solid var(--line)}
th{background:#f8fafc;color:var(--sub);font-weight:600;font-size:12.5px;
  text-transform:uppercase;letter-spacing:.3px}
tbody tr:hover{background:#f8fafc}
td.num{text-align:right;font-variant-numeric:tabular-nums;font-weight:600}
.badge{display:inline-block;padding:2px 10px;border-radius:999px;font-size:12px;font-weight:600}
.b-free{background:#dcfce7;color:#166534}.b-paid{background:#dbeafe;color:#1e40af}
.b-nego{background:#fef3c7;color:#92400e}
.rank{display:inline-flex;width:22px;height:22px;border-radius:6px;background:#eef2ff;color:#3730a3;
  font-size:12px;font-weight:700;align-items:center;justify-content:center;margin-right:8px}
.footer{text-align:center;color:var(--sub);font-size:12.5px;margin-top:30px}
@media(max-width:820px){.kpis{grid-template-columns:repeat(2,1fr)}.grid2{grid-template-columns:1fr}
  .hero{padding:32px 24px}.hero h1{font-size:23px}}
</style>
</head>
<body>
<div class="hero">
  <h1>{{ title }}</h1>
  <div class="meta">数据来源：www.idatafield.com 公开门户接口 · 报告生成时间 {{ generatedAt }}</div>
  <span class="tag">星罗数场 · 可信数据流通平台运营洞察</span>
</div>
<div class="wrap">
  <div class="kpis">
    {% for k in kpis %}<div class="kpi"><div class="v">{{ k.value }}</div><div class="l">{{ k.label }}</div></div>{% endfor %}
  </div>

  <div class="section">
    <h2>核心运营洞察</h2>
    <div class="desc">基于全量公开目录数据自动归纳的关键结论</div>
    <ol class="insights">{% for i in insights %}<li>{{ i }}</li>{% endfor %}</ol>
  </div>

  <div class="section">
    <h2>数据产品供给结构</h2>
    <div class="desc">行业 / 供方 / 数据主体 / 定价 / 类型多维分布</div>
    <div class="grid2">
      <div id="c_industry" class="chart tall"></div>
      <div id="c_provider" class="chart tall"></div>
      <div id="c_subject" class="chart"></div>
      <div id="c_pricing" class="chart"></div>
    </div>
  </div>

  <div class="section">
    <h2>上架趋势与活跃度</h2>
    <div class="desc">产品上架月度节奏反映平台运营推广节点</div>
    <div id="c_trend" class="chart"></div>
  </div>

  <div class="section">
    <h2>热门数据产品 TOP{{ top_products|length }}</h2>
    <div class="desc">按访问量排序，反映市场需求热度</div>
    <table><thead><tr><th>#</th><th>产品名称</th><th>供方</th><th>行业</th><th>定价</th><th style="text-align:right">访问量</th></tr></thead>
    <tbody>{% for p in top_products %}<tr>
      <td><span class="rank">{{ loop.index }}</span></td>
      <td>{{ p.name }}</td><td>{{ p.provider }}</td><td>{{ p.industry }}</td>
      <td><span class="badge {{ p.badge }}">{{ p.pricing }}</span></td>
      <td class="num">{{ p.visits }}</td></tr>{% endfor %}</tbody></table>
  </div>

  <div class="section">
    <h2>数据空间生态</h2>
    <div class="desc">空间类型构成与挂载产品规模</div>
    <div class="grid2">
      <div id="c_spacetype" class="chart"></div>
      <div id="c_sceneindustry" class="chart"></div>
    </div>
    <table style="margin-top:20px"><thead><tr><th>数据空间</th><th>类型</th><th>运营主体</th>
      <th style="text-align:right">产品数</th><th style="text-align:right">成员数</th><th style="text-align:right">交易数</th></tr></thead>
    <tbody>{% for s in spaces %}<tr><td>{{ s.name }}</td><td>{{ s.type }}</td><td>{{ s.owner }}</td>
      <td class="num">{{ s.products }}</td><td class="num">{{ s.members }}</td><td class="num">{{ s.trades }}</td></tr>{% endfor %}</tbody></table>
  </div>

  <div class="section">
    <h2>应用场景与数据需求</h2>
    <div class="desc">场景落地行业分布与需求侧活跃情况</div>
    <table><thead><tr><th>热门场景</th><th>行业</th><th>所属空间</th><th style="text-align:right">访问量</th></tr></thead>
    <tbody>{% for s in top_scenes %}<tr><td>{{ s.name }}</td><td>{{ s.industry }}</td><td>{{ s.space }}</td>
      <td class="num">{{ s.visits }}</td></tr>{% endfor %}</tbody></table>
    {% if demands %}<h2 style="margin-top:26px">最新数据需求</h2>
    <table style="margin-top:12px"><thead><tr><th>需求名称</th><th>行业</th><th>地区</th><th>发布时间</th></tr></thead>
    <tbody>{% for d in demands %}<tr><td>{{ d.name }}</td><td>{{ d.industry }}</td><td>{{ d.region }}</td><td>{{ d.publishTime }}</td></tr>{% endfor %}</tbody></table>{% endif %}
  </div>

  <div class="footer">本报告由 idatafield-mcp 自动生成 · 数据截至 {{ generatedAt }} · 仅供运营分析参考</div>
</div>
<script>{{ echarts_js }}</script>
<script>
const DATA = {{ data_json }};
const PALETTE = ['#2563eb','#0ea5e9','#10b981','#f59e0b','#8b5cf6','#f43f5e','#14b8a6','#6366f1','#ec4899','#84cc16'];
function bar(el, items, horizontal, color){
  const c = echarts.init(document.getElementById(el));
  const names = items.map(x=>x.name), vals = items.map(x=>x.value);
  c.setOption({
    color:[color||'#2563eb'],
    tooltip:{trigger:'axis',axisPointer:{type:'shadow'}},
    grid:{left:horizontal?160:50,right:30,top:20,bottom:horizontal?20:90},
    xAxis: horizontal?{type:'value',splitLine:{lineStyle:{color:'#eef2f7'}}}
      :{type:'category',data:names,axisLabel:{interval:0,rotate:35,fontSize:11,color:'#6b7688'}},
    yAxis: horizontal?{type:'category',data:names.slice().reverse(),axisLabel:{fontSize:12,color:'#374151'}}
      :{type:'value',splitLine:{lineStyle:{color:'#eef2f7'}}},
    series:[{type:'bar',data:horizontal?vals.slice().reverse():vals,barWidth:'55%',
      itemStyle:{borderRadius:horizontal?[0,6,6,0]:[6,6,0,0],
        color:new echarts.graphic.LinearGradient(0,0,horizontal?1:0,horizontal?0:1,
          [{offset:0,color:color||'#2563eb'},{offset:1,color:'#0ea5e9'}])},
      label:{show:true,position:horizontal?'right':'top',fontSize:11,color:'#6b7688'}}]
  });
  window.addEventListener('resize',()=>c.resize());
}
function pie(el, items, rose){
  const c = echarts.init(document.getElementById(el));
  c.setOption({
    color:PALETTE,
    tooltip:{trigger:'item',formatter:'{b}: {c} ({d}%)'},
    legend:{bottom:0,textStyle:{color:'#6b7688',fontSize:12}},
    series:[{type:'pie',radius:rose?['35%','65%']:['40%','68%'],center:['50%','45%'],
      roseType:rose?'radius':false,
      data:items.map(x=>({name:x.name,value:x.value})),
      label:{formatter:'{b}\n{d}%',fontSize:12,color:'#374151'},
      itemStyle:{borderRadius:6,borderColor:'#fff',borderWidth:2}}]
  });
  window.addEventListener('resize',()=>c.resize());
}
function trend(el, items){
  const c = echarts.init(document.getElementById(el));
  c.setOption({
    color:['#2563eb'],
    tooltip:{trigger:'axis'},
    grid:{left:50,right:30,top:30,bottom:50},
    xAxis:{type:'category',data:items.map(x=>x.month),boundaryGap:false,
      axisLabel:{color:'#6b7688'}},
    yAxis:{type:'value',splitLine:{lineStyle:{color:'#eef2f7'}}},
    series:[{type:'line',data:items.map(x=>x.count),smooth:true,symbol:'circle',symbolSize:8,
      lineStyle:{width:3},
      areaStyle:{color:new echarts.graphic.LinearGradient(0,0,0,1,
        [{offset:0,color:'rgba(37,99,235,.25)'},{offset:1,color:'rgba(37,99,235,.02)'}])},
      label:{show:true,position:'top',color:'#6b7688'}}]
  });
  window.addEventListener('resize',()=>c.resize());
}
const P = DATA.products;
bar('c_industry', P.byIndustry, true, '#2563eb');
bar('c_provider', P.byProvider, true, '#0ea5e9');
pie('c_subject', P.bySubject, false);
pie('c_pricing', P.byPricing, true);
trend('c_trend', P.publishTrend);
pie('c_spacetype', DATA.spaces.byType, false);
bar('c_sceneindustry', DATA.scenes.byIndustry, true, '#10b981');
</script>
</body>
</html>"""


def render_html(analysis: dict, title: str, echarts_js: str) -> str:
    ov = analysis["overview"]
    p = analysis["products"]
    badge = {"免费": "b-free", "付费": "b-paid", "面议": "b-nego"}
    kpis = [
        {"label": "数据产品", "value": ov["productTotal"]},
        {"label": "数据空间", "value": ov["spaceTotal"]},
        {"label": "应用场景", "value": ov["sceneTotal"]},
        {"label": "数据需求", "value": ov["demandTotal"]},
        {"label": "供方主体", "value": ov["providerCount"]},
        {"label": "覆盖行业", "value": ov["industryCount"]},
        {"label": "累计访问量", "value": f"{ov['totalVisits']:,}"},
        {"label": "平均访问/产品", "value": p["avgVisits"]},
    ]
    top_products = [dict(x, badge=badge.get(x["pricing"], "b-nego"))
                    for x in p["topByVisits"]]
    ctx = {
        "title": title, "generatedAt": analysis["generatedAt"],
        "kpis": kpis, "insights": analysis["insights"],
        "top_products": top_products,
        "spaces": analysis["spaces"]["topByProducts"],
        "top_scenes": analysis["scenes"]["topByVisits"],
        "demands": analysis["demands"][:10],
        "echarts_js": echarts_js,
        "data_json": json.dumps(analysis, ensure_ascii=False),
    }
    return Template(_TEMPLATE).render(**ctx)
