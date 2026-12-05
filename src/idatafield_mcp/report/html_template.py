"""美观的单文件 HTML 运营报告模板（内联 ECharts，支持维度裁剪）。"""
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
  background:var(--bg);color:var(--ink);line-height:1.65;-webkit-font-smoothing:antialiased}
.wrap{max-width:1320px;margin:0 auto;padding:0 20px 64px}
.layout{display:grid;grid-template-columns:220px minmax(0,1fr);gap:28px;align-items:start}
.content{min-width:0}
.hero{background:linear-gradient(135deg,#1e3a8a 0%,#2563eb 45%,#0ea5e9 100%);
  color:#fff;padding:52px 42px;border-radius:0 0 30px 30px;margin-bottom:28px;
  box-shadow:0 12px 40px rgba(37,99,235,.25)}
.hero h1{font-size:31px;font-weight:800;letter-spacing:.5px;margin-bottom:10px}
.hero .meta{font-size:14px;opacity:.92}
.hero .tag{display:inline-block;background:rgba(255,255,255,.18);padding:3px 12px;
  border-radius:999px;font-size:12px;margin-top:16px;margin-right:8px;backdrop-filter:blur(4px)}
.kpis{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-bottom:28px}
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
.kpi:nth-child(9)::before{background:var(--violet)}
.kpi .v{font-size:30px;font-weight:800;line-height:1.2}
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
th{background:#f8fafc;color:var(--sub);font-weight:600;font-size:12.5px;letter-spacing:.3px}
tbody tr:hover{background:#f8fafc}
td.num{text-align:right;font-variant-numeric:tabular-nums;font-weight:600}
.badge{display:inline-block;padding:2px 10px;border-radius:999px;font-size:12px;font-weight:600}
.b-free{background:#dcfce7;color:#166534}.b-paid{background:#dbeafe;color:#1e40af}
.b-nego{background:#fef3c7;color:#92400e}
.b-high{background:#fee2e2;color:#b91c1c}.b-mid{background:#fef3c7;color:#92400e}
.b-p0{background:#fee2e2;color:#b91c1c}.b-p1{background:#fef3c7;color:#92400e}
.b-p2{background:#dcfce7;color:#166534}
.riskcard{display:flex;gap:14px;padding:14px 16px;border:1px solid var(--line);
  border-radius:12px;margin-bottom:10px;background:#fff}
.riskcard.opp{background:#f0fdf4;border-color:#bbf7d0}
.riskcard .txt{font-size:14px}.riskcard .txt b{display:block;margin-bottom:2px}
.toc{position:sticky;top:18px;background:var(--card);border:1px solid var(--line);
  border-radius:16px;padding:16px;box-shadow:var(--shadow);
  max-height:calc(100vh - 36px);overflow:auto}
.toc h2{font-size:15px;font-weight:700;color:var(--ink);padding:2px 8px}
.toc ul{list-style:none;display:flex;flex-direction:column;gap:4px;margin-top:10px}
.toc a{display:block;padding:8px 12px;border-radius:8px;background:transparent;
  color:#334155;text-decoration:none;font-size:13px;transition:background .15s,color .15s}
.toc a:hover{background:#f1f5f9;color:#1e40af}
.toc a.active{background:#dbeafe;color:#1e40af;font-weight:600}
.section{scroll-margin-top:20px}
html{scroll-behavior:smooth}
.rank{display:inline-flex;width:22px;height:22px;border-radius:6px;background:#eef2ff;color:#3730a3;
  font-size:12px;font-weight:700;align-items:center;justify-content:center;margin-right:8px}
.footer{text-align:center;color:var(--sub);font-size:12.5px;margin-top:30px;line-height:1.9}
.note{background:#f8fafc;border:1px solid var(--line);border-radius:12px;padding:14px 16px;
  color:var(--sub);font-size:13px;margin-top:8px}
@media(max-width:980px){
  .layout{display:block}
  .content{min-width:0}
  .toc{position:static;margin-bottom:20px;max-height:none}
  .toc ul{flex-direction:row;flex-wrap:wrap}
  .toc a{display:inline-block;border-radius:999px;background:#f1f5f9}
}
@media(max-width:820px){.kpis{grid-template-columns:repeat(2,1fr)}.grid2{grid-template-columns:1fr}
  .hero{padding:34px 24px}.hero h1{font-size:23px}}
</style>
</head>
<body>
<div class="hero">
  <h1>{{ title }}</h1>
  <div class="meta">数据来源：www.idatafield.com 公开门户接口 · 报告生成时间 {{ generatedAt }}</div>
  <span class="tag">星罗数场 · 可信数据流通平台</span>
  <span class="tag">分析维度 {{ secs|length }} 项</span>
</div>
<div class="wrap">
  <div class="layout">
  <nav class="toc" aria-label="报告目录">
    <h2>目录</h2>
    <ul>
      <li><a href="#conclusions">核心结论</a></li>
      {% if 'supply' in secs %}<li><a href="#supply">供给结构</a></li>{% endif %}
      {% if 'providers' in secs %}<li><a href="#providers">供方竞争</a></li>{% endif %}
      {% if 'pricing' in secs %}<li><a href="#pricing">定价模式</a></li>{% endif %}
      {% if 'trend' in secs %}<li><a href="#trend">上架趋势</a></li>{% endif %}
      {% if 'spaces' in secs %}<li><a href="#spaces">数据空间</a></li>{% endif %}
      {% if 'scenes' in secs or 'demands' in secs %}<li><a href="#scenes">场景与需求</a></li>{% endif %}
      {% if risks %}<li><a href="#risks">风险与机会</a></li>{% endif %}
      {% if actions %}<li><a href="#actions">行动建议</a></li>{% endif %}
      <li><a href="#notes">口径说明</a></li>
    </ul>
  </nav>
  <main class="content">
  {% if 'overview' in secs and kpis %}
  <div class="kpis">
    {% for k in kpis %}<div class="kpi"><div class="v">{{ k.value }}</div><div class="l">{{ k.label }}</div></div>{% endfor %}
  </div>
  <div class="section" id="conclusions">
    <h2>核心结论</h2>
    <div class="desc">结论先行：以下为基于全量公开目录数据自动归纳的关键判断</div>
    <ol class="insights">{% for i in insights %}<li>{{ i }}</li>{% endfor %}</ol>
  </div>
  {% endif %}

  {% if 'supply' in secs %}
  <div class="section" id="supply">
    <h2>数据产品供给结构</h2>
    <div class="desc">行业分布、数据主体构成与产品类型</div>
    <div class="grid2">
      <div id="c_industry" class="chart tall"></div>
      <div id="c_subject" class="chart"></div>
      <div id="c_type" class="chart"></div>
    </div>
  </div>
  {% endif %}

  {% if 'providers' in secs %}
  <div class="section" id="providers">
    <h2>供方竞争与热门产品</h2>
    <div class="desc">按访问量识别头部供方与需求热度</div>
    <div id="c_provider" class="chart tall"></div>
    {% if concentration %}
    <div class="note" style="margin-top:12px">
      供方集中度：产品 CR3 <b>{{ concentration.cr3Products }}%</b>、CR5 <b>{{ concentration.cr5Products }}%</b>；
      访问 CR3 <b>{{ concentration.cr3Visits }}%</b>、CR5 <b>{{ concentration.cr5Visits }}%</b>；
      HHI <b>{{ concentration.hhiProducts }}</b>（0-10000，越高越集中）。
    </div>
    {% endif %}
    {% if provider_rows %}
    <h3 style="font-size:14px;margin:18px 0 8px">头部供方明细</h3>
    <table><thead><tr><th>#</th><th>供方</th><th style="text-align:right">产品数</th><th style="text-align:right">累计访问</th><th style="text-align:right">平均访问</th><th>主行业</th><th>定价结构</th></tr></thead>
    <tbody>{% for s in provider_rows %}<tr>
      <td><span class="rank">{{ loop.index }}</span></td>
      <td>{{ s.name }}</td><td class="num">{{ s.products }}</td><td class="num">{{ s.visits }}</td>
      <td class="num">{{ s.avgVisits }}</td><td>{{ s.topIndustry }}</td><td>{{ s.pricingText }}</td></tr>{% endfor %}</tbody></table>
    {% endif %}
    <h3 style="font-size:14px;margin:20px 0 8px">热门数据产品</h3>
    <table><thead><tr><th>#</th><th>产品名称</th><th>供方</th><th>行业</th><th>定价</th><th style="text-align:right">访问量</th></tr></thead>
    <tbody>{% for p in top_products %}<tr>
      <td><span class="rank">{{ loop.index }}</span></td>
      <td>{{ p.name }}</td><td>{{ p.provider }}</td><td>{{ p.industry }}</td>
      <td><span class="badge {{ p.badge }}">{{ p.pricing }}</span></td>
      <td class="num">{{ p.visits }}</td></tr>{% endfor %}</tbody></table>
  </div>
  {% endif %}

  {% if 'pricing' in secs %}
  <div class="section" id="pricing">
    <h2>定价模式</h2>
    <div class="desc">免费 / 付费 / 面议构成，反映商业化程度</div>
    <div id="c_pricing" class="chart"></div>
  </div>
  {% endif %}

  {% if 'trend' in secs %}
  <div class="section" id="trend">
    <h2>上架趋势与运营节奏</h2>
    <div class="desc">产品上架月度节奏，识别集中上线与推广节点</div>
    <div id="c_trend" class="chart"></div>
  </div>
  {% endif %}

  {% if 'spaces' in secs %}
  <div class="section" id="spaces">
    <h2>数据空间生态</h2>
    <div class="desc">空间类型构成与挂载产品规模</div>
    <div class="grid2"><div id="c_spacetype" class="chart"></div><div class="note">数据空间是平台运营的核心载体：观察空间类型、成员数与产品挂载量，可评估生态活跃度。</div></div>
    <table style="margin-top:20px"><thead><tr><th>数据空间</th><th>类型</th><th>运营主体</th>
      <th style="text-align:right">产品数</th><th style="text-align:right">成员数</th><th style="text-align:right">交易数</th></tr></thead>
    <tbody>{% for s in spaces %}<tr><td>{{ s.name }}</td><td>{{ s.type }}</td><td>{{ s.owner }}</td>
      <td class="num">{{ s.products }}</td><td class="num">{{ s.members }}</td><td class="num">{{ s.trades }}</td></tr>{% endfor %}</tbody></table>
  </div>
  {% endif %}

  {% if 'scenes' in secs or 'demands' in secs %}
  <div class="section" id="scenes">
    <h2>应用场景与数据需求</h2>
    <div class="desc">场景落地行业分布与需求侧活跃情况</div>
    {% if 'scenes' in secs %}<div id="c_sceneindustry" class="chart tall"></div>
    <table style="margin-top:16px"><thead><tr><th>热门场景</th><th>行业</th><th>所属空间</th><th style="text-align:right">访问量</th></tr></thead>
    <tbody>{% for s in top_scenes %}<tr><td>{{ s.name }}</td><td>{{ s.industry }}</td><td>{{ s.space }}</td>
      <td class="num">{{ s.visits }}</td></tr>{% endfor %}</tbody></table>{% endif %}
    {% if 'demands' in secs %}<h2 style="margin-top:26px">最新数据需求</h2>
    <table style="margin-top:12px"><thead><tr><th>需求名称</th><th>行业</th><th>地区</th><th>发布时间</th></tr></thead>
    <tbody>{% for d in demands %}<tr><td>{{ d.name }}</td><td>{{ d.industry }}</td><td>{{ d.region }}</td><td>{{ d.publishTime }}</td></tr>{% endfor %}</tbody></table>{% endif %}
  </div>
  {% endif %}

  {% if risks %}
  <div class="section" id="risks">
    <h2>风险与机会</h2>
    <div class="desc">基于供给、需求、流量与空间数据的事实性判断，按风险优先排序</div>
    {% for r in risks %}
    <div class="riskcard{% if r.kind == 'opportunity' %} opp{% endif %}">
      <span class="badge {{ r.badgeClass }}">{{ r.badge }}</span>
      <div class="txt"><b>{{ r.title }}</b>{{ r.detail }}</div>
    </div>
    {% endfor %}
  </div>
  {% endif %}

  {% if actions %}
  <div class="section" id="actions">
    <h2>行动建议</h2>
    <div class="desc">按优先级排序，聚焦供需撮合、节奏运营与商业化转化</div>
    <table><thead><tr><th style="width:70px">优先级</th><th style="width:130px">方向</th><th>建议动作</th></tr></thead>
    <tbody>{% for a in actions %}<tr>
      <td><span class="badge b-{{ a.priority|lower }}">{{ a.priority }}</span></td>
      <td>{{ a.title }}</td><td>{{ a.detail }}</td></tr>{% endfor %}</tbody></table>
  </div>
  {% endif %}

  <div class="section" id="notes">
    <h2>附录：口径说明</h2>
    <div class="desc">数据边界与指标定义</div>
    <div class="note" style="line-height:2">
      数据来源：www.idatafield.com 公开门户接口，快照时间 {{ generatedAt }}（公开目录快照，非实时）。<br>
      定价口径：按平台 isFree 字段划分免费 / 付费 / 面议，不代表实际成交价格。<br>
      访问口径：访问量为产品累计 PV，不等于成交；使用量为平台统计的产品使用次数。<br>
      需求口径：需求大厅公开需求 {{ demand_total }} 条{% if demand_total < 10 %}，样本有限，相关结论仅作方向性参考{% endif %}{% if invalid_demands %}；其中 {{ invalid_demands }} 条为无实质内容的无效需求{% endif %}。<br>
      范围说明：本报告基于公开目录数据，不含个人订单、成交金额与收款信息。
    </div>
  </div>

  <div class="footer">
    本报告由 idatafield-mcp 自动生成 · 数据截至 {{ generatedAt }}
  </div>
  </main>
  </div>
</div>
<script>{{ echarts_js }}</script>
<script>
const DATA = {{ data_json }};
const P = DATA.products || {};
const PALETTE = ['#2563eb','#0ea5e9','#10b981','#f59e0b','#8b5cf6','#f43f5e','#14b8a6','#6366f1','#ec4899','#84cc16'];
function el(id){ return document.getElementById(id); }
function bar(id, items, horizontal, color){
  if(!el(id) || !items || !items.length) return;
  const c = echarts.init(el(id));
  const names = items.map(x=>x.name), vals = items.map(x=>x.value);
  c.setOption({
    color:[color||'#2563eb'], tooltip:{trigger:'axis',axisPointer:{type:'shadow'}},
    grid:{left:horizontal?170:50,right:40,top:16,bottom:horizontal?16:80},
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
function pie(id, items, rose){
  if(!el(id) || !items || !items.length) return;
  const c = echarts.init(el(id));
  c.setOption({
    color:PALETTE, tooltip:{trigger:'item',formatter:'{b}: {c} ({d}%)'},
    legend:{bottom:0,textStyle:{color:'#6b7688',fontSize:12}},
    series:[{type:'pie',radius:rose?['35%','65%']:['40%','68%'],center:['50%','45%'],
      roseType:rose?'radius':false,data:items.map(x=>({name:x.name,value:x.value})),
      label:{formatter:'{b}\n{d}%',fontSize:12,color:'#374151'},
      itemStyle:{borderRadius:6,borderColor:'#fff',borderWidth:2}}]
  });
  window.addEventListener('resize',()=>c.resize());
}
function trend(id, items){
  if(!el(id) || !items || !items.length) return;
  const c = echarts.init(el(id));
  c.setOption({color:['#2563eb'],tooltip:{trigger:'axis'},
    grid:{left:50,right:30,top:30,bottom:50},
    xAxis:{type:'category',data:items.map(x=>x.month),boundaryGap:false,axisLabel:{color:'#6b7688'}},
    yAxis:{type:'value',splitLine:{lineStyle:{color:'#eef2f7'}}},
    series:[{type:'line',data:items.map(x=>x.count),smooth:true,symbol:'circle',symbolSize:8,lineStyle:{width:3},
      areaStyle:{color:new echarts.graphic.LinearGradient(0,0,0,1,[{offset:0,color:'rgba(37,99,235,.25)'},{offset:1,color:'rgba(37,99,235,.02)'}])},
      label:{show:true,position:'top',color:'#6b7688'}}]
  });
  window.addEventListener('resize',()=>c.resize());
}
bar('c_industry', P.byIndustry, true, '#2563eb');
bar('c_provider', P.byProvider, true, '#0ea5e9');
pie('c_subject', P.bySubject, false);
pie('c_type', P.byType, false);
pie('c_pricing', P.byPricing, true);
trend('c_trend', P.publishTrend);
pie('c_spacetype', DATA.spaces && DATA.spaces.byType, false);
bar('c_sceneindustry', DATA.scenes && DATA.scenes.byIndustry, true, '#10b981');
(function(){
  const links = Array.from(document.querySelectorAll('.toc a[href^="#"]'));
  const map = new Map(links.map(a => [a.getAttribute('href').slice(1), a]));
  const targets = Array.from(map.keys()).map(id => document.getElementById(id)).filter(Boolean);
  if(!targets.length) return;
  const io = new IntersectionObserver(entries => {
    entries.forEach(en => {
      if(en.isIntersecting){
        links.forEach(a => a.classList.remove('active'));
        const link = map.get(en.target.id);
        if(link) link.classList.add('active');
      }
    });
  }, {rootMargin:'-15% 0px -75% 0px', threshold:0});
  targets.forEach(t => io.observe(t));
})();
</script>
</body>
</html>"""


def render_html(analysis: dict, title: str, echarts_js: str) -> str:
    ov = analysis.get("overview") or {}
    p = analysis.get("products") or {}
    secs = analysis.get("sections") or []
    badge = {"免费": "b-free", "付费": "b-paid", "面议": "b-nego"}
    kpis = []
    if ov:
        kpis = [
            {"label": "数据产品", "value": ov.get("productTotal", 0)},
            {"label": "数据空间", "value": ov.get("spaceTotal", 0)},
            {"label": "数据资源", "value": ov.get("resourceTotal", 0)},
            {"label": "应用场景", "value": ov.get("sceneTotal", 0)},
            {"label": "数据需求", "value": ov.get("demandTotal", 0)},
            {"label": "供方主体", "value": ov.get("providerCount", 0)},
            {"label": "覆盖行业", "value": ov.get("industryCount", 0)},
            {"label": "累计访问量", "value": f"{ov.get('totalVisits', 0):,}"},
            {"label": "平均访问/产品", "value": p.get("avgVisits", 0)},
        ]
    top_products = [dict(x, badge=badge.get(x.get("pricing"), "b-nego"))
                    for x in (p.get("topByVisits") or [])]
    def _pricing_text(d):
        d = d or {}
        parts = [f"{k}{v}" for k, v in d.items() if v]
        return " / ".join(parts) or "-"
    provider_rows = [dict(x, pricingText=_pricing_text(x.get("pricing")))
                     for x in (p.get("providerStats") or [])]
    concentration = p.get("concentration") or {}
    risk_rows = []
    for r in analysis.get("risks") or []:
        if r.get("kind") == "opportunity":
            badge_text, badge_cls = "机会", "b-free"
        elif r.get("level") == "高":
            badge_text, badge_cls = "高", "b-high"
        elif r.get("level") == "中":
            badge_text, badge_cls = "中", "b-mid"
        else:
            badge_text, badge_cls = "低", "b-free"
        risk_rows.append(dict(r, badge=badge_text, badgeClass=badge_cls))
    demand_total = ov.get("demandTotal") or 0
    invalid_demands = sum(1 for d in (analysis.get("demands") or [])
                          if len(str(d.get("name") or "").strip()) <= 2)
    ctx = {
        "title": title, "generatedAt": analysis.get("generatedAt", ""),
        "kpis": kpis, "insights": analysis.get("insights") or [],
        "top_products": top_products,
        "provider_rows": provider_rows,
        "concentration": concentration,
        "risks": risk_rows, "actions": analysis.get("actions") or [],
        "demand_total": demand_total, "invalid_demands": invalid_demands,
        "spaces": (analysis.get("spaces") or {}).get("topByProducts") or [],
        "top_scenes": (analysis.get("scenes") or {}).get("topByVisits") or [],
        "demands": (analysis.get("demands") or [])[:10],
        "secs": set(secs),
        "echarts_js": echarts_js,
        "data_json": json.dumps(analysis, ensure_ascii=False),
    }
    return Template(_TEMPLATE).render(**ctx)
