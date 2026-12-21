# report.py
from pathlib import Path
from config import PATH_REPORTS
from utils import ensure_dir, get_logger

logger = get_logger("report")


def write_equity_risk_md(
    stat_summary: dict,
    kupiec_result: dict,
    chart_names: list,
    out_name: str = "equity_risk_report.md"
):
    """权益风险 Markdown 报告：统计、VaR回测、附图"""
    ensure_dir(PATH_REPORTS)
    p = Path(PATH_REPORTS) / out_name
    md = [
        "# 权益风险计量报告",
        "",
        "## 基础统计",
        "",
    ]
    for k, v in stat_summary.items():
        if isinstance(v, (int, float)):
            md.append(f"- {k}: {v:.6f}")
        else:
            md.append(f"- {k}: {v}")
    md.extend([
        "",
        "## Kupiec VaR 回测结果",
        "",
    ])
    for k, v in kupiec_result.items():
        md.append(f"- {k}: {v}")

    md.extend([
        "",
        "## 附图",
        "",
    ])
    for c in chart_names:
        md.append(f"![{c}](../charts/{c})")

    content = "\n".join(md)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)
    logger.info(f"权益风险报告写入：{p}")


def write_fixed_deriv_md(
    bond_result: dict,
    option_result: dict,
    out_name: str = "fixed_deriv_report.md"
):
    """固收+衍生品估值报告"""
    ensure_dir(PATH_REPORTS)
    p = Path(PATH_REPORTS) / out_name
    md = [
        "# 固收与衍生品估值报告",
        "",
        "## 债券计算结果",
        "",
    ]
    for k, v in bond_result.items():
        md.append(f"- {k}: {v:.4f}")

    md.extend([
        "",
        "## 期权定价与希腊字母",
        "",
    ])
    for k, v in option_result.items():
        md.append(f"- {k}: {v:.4f}")

    content = "\n".join(md)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)
    logger.info(f"固收衍生品报告写入：{p}")
