"""端到端贯通测试：运行时登录 -> 维度分析 -> 报告 -> 个人数据 -> 登出。"""
import os, sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.stdout.reconfigure(encoding="utf-8")
for k in ("IDATAFIELD_USERNAME", "IDATAFIELD_PASSWORD", "IDATAFIELD_TOKEN"):
    os.environ.pop(k, None)
os.environ["IDATAFIELD_CACHE_DIR"] = str(Path(__file__).resolve().parents[1] / ".tools" / "e2e_cache")

from idatafield_mcp import server

print("1) 初始状态:", json.dumps(server.get_connection_status(), ensure_ascii=False)[:160])
print("2) 运行时登录:", json.dumps(server.configure_credentials(username="13637058658", password="nbnbnb110!"), ensure_ascii=False)[:200])

a = server.analyze_operations(sections="pricing,trend")
print("3) 维度裁剪:", a["sections"], "| products keys=", list(a.get("products", {}).keys()))

out = Path(__file__).resolve().parents[1] / "reports" / "e2e"
rep = server.generate_operations_report(output_dir=str(out), format="both", sections="supply,pricing,trend")
print("4) 运营报告:", [Path(f).name for f in rep["files"]])
html = Path(rep["files"][0]).read_text(encoding="utf-8")
print("   含供给:", "数据产品供给结构" in html, "| 含定价:", "定价模式" in html,
      "| 含趋势:", "上架趋势" in html, "| 不含空间:", "数据空间生态" not in html)

pa = server.analyze_personal()
print("5) 个人指标:", json.dumps(pa["metrics"], ensure_ascii=False)[:220])
prep = server.generate_personal_report(output_dir=str(out), format="both")
print("6) 个人报告:", [Path(f).name for f in prep["files"]])

print("7) 登出:", json.dumps(server.logout(), ensure_ascii=False)[:120])
