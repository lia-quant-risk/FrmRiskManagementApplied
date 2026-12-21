# 独立数据质量校验模块
# 用途：在拉取清洗落地完成之后，单独读取全量历史数据做风控校验
# 校验规则：空值占比、单日涨跌幅超限、极端跳空、年度交易日数量检查

import os
from pathlib import Path
import pandas as pd
from typing import List, Tuple


class DataQualityChecker:
    def __init__(self, cleaned_root: str = "data/cleaned"):
        PROJECT_ROOT = Path(__file__).parent.parent
        root_dir = PROJECT_ROOT / cleaned_root
        self.cleaned_root = root_dir

    def check_one_ticker(self, ticker_code: str) -> Tuple[bool, List[str]]:
        """读取单个标的完整清洗表，执行全套校验"""
        issues = []
        file_path = os.path.join(self.cleaned_root, f"{ticker_code}.csv")
        if not os.path.exists(file_path):
            issues.append("文件不存在")
            return False, issues

        df = pd.read_csv(file_path, parse_dates=["date"], index_col="date")
        if len(df) < 2:
            issues.append("样本数量过少，跳过统计校验")
            return False, issues

        # 校验1：空值占比
        null_ratio = df.isnull().sum().max() / len(df)
        if null_ratio > 0.01:
            issues.append(f"空值占比过高：{null_ratio:.2%}，超过1%阈值")

        close = df["close"]
        daily_pct = close.pct_change().dropna()

        # 校验2：单日涨跌幅超限
        if not daily_pct.empty:
            max_pct_change = daily_pct.abs().max()
            if max_pct_change > 0.15:
                issues.append(f"单日涨跌幅超限：最大{max_pct_change:.2%}，超过15%阈值，可能复权异常")

        # 校验3：极端跳空，加样本门槛
        if len(df) >= 60 and not daily_pct.empty:
            max_gap = daily_pct.abs().quantile(0.999)
            if max_gap > 0.2:
                issues.append(f"极端价格跳空：99.9%分位涨跌幅{max_gap:.2%}，数据异常风险")

        # 校验4：交易日数量合理性（长周期校验）
        years = (df.index[-1] - df.index[0]).days / 365
        expected_days = years * 250
        if len(df) < expected_days * 0.9:
            issues.append(f"交易日数量偏少：实际{len(df)}天，预期约{int(expected_days)}天，可能缺失数据")

        ok = len(issues) == 0
        return ok, issues

    def check_list(self, ticker_list: List[str]):
        """批量校验一组标的，打印报告"""
        for code in ticker_list:
            passed, msg_list = self.check_one_ticker(code)
            if passed:
                print(f"✅ {code}: 校验通过")
            else:
                print(f"❌ {code}: 发现异常")
                for m in msg_list:
                    print(f"    - {m}")


if __name__ == "__main__":
    checker = DataQualityChecker()
    target_list = ["sh.600000"]
    checker.check_list(target_list)
