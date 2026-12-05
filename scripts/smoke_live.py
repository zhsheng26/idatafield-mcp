"""只读冒烟测试：跑通公开工具 + 运营分析 + 生成样例报告。"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.stdout.reconfigure(encoding="utf-8")
from idatafield_mcp.client import ApiClient
from idatafield_mcp.auth import AuthManager
from idatafield_mcp import catalog, analysis
from idatafield_mcp.report import build_html_report, build_excel_report

client = ApiClient(AuthManager())
print("== 公开工具冒烟 ==")
print("产品检索:", catalog.search_products(client, page_size=2)["total"])
print("空间:", catalog.list_spaces(client, page_size=2)["total"])
print("场景:", catalog.list_scenes(client, page_size=2)["total"])
print("需求:", catalog.list_demands(client, page_size=2)["total"])
print("资源:", catalog.list_resources(client, page_size=2)["total"])
print("全局:", {k:v for k,v in catalog.global_search(client, page_size=1).items() if k.endswith('Count')})
print("\n== 运营分析 ==")
a = analysis.build_operations_analysis(client)
print("概览:", json.dumps(a["overview"], ensure_ascii=False))
print("洞察数:", len(a["insights"]))
for i in a["insights"]: print(" -", i)
out = Path(__file__).resolve().parents[1] / "reports"
h = build_html_report(a, out / "sample_operations.html")
x = build_excel_report(a, out / "sample_operations.xlsx")
print("\nHTML:", h, h.stat().st_size, "bytes")
print("Excel:", x, x.stat().st_size, "bytes")
