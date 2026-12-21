# main_equity_risk.py
"""
权益方向:收益率、波动率、VaR ES、回测
依赖:01_stats_basic, 02_ts_analysis, volatility.py, VaR_ES.py
"""
import os
import sys
from pathlib import Path

# 拿到 indicator_calc 文件夹路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from loader import BaostockDailyPipeline
from config import (
    ROLLING_WINDOW_VAR,
    CONF_LEVEL_95,
    P_TAIL_95,
    PATH_CHARTS,
    PATH_REPORTS
)
from utils import get_logger, simple_return
from src.volatility import rolling_volatility, riskmetrics_ewma_vol, garch11_volatility
from src.VaR_ES import var_es_historical, rolling_hist_var_es, kupiec_test
from visualization import plot_return_series, plot_volatility_compare, plot_var_backtest
from report import write_equity_risk_md

logger = get_logger("equity_risk")


if __name__ == "__main__":
    logger.info("===== 权益风险指标计算开始 =====")
    tickers = ["sh.600000", "sz.000001"]
    pipeline = BaostockDailyPipeline()
    price_df = pipeline.load_close_matrix(tickers)
    # 保留逻辑：只删除整行全部为空，避免单标的短期缺失直接丢掉整条时间
    price_df = price_df.dropna(how="all")

    all_results = {}

    # 循环每一只标的
    for ticker in price_df.columns:
        logger.info(f"---------- 开始计算：{ticker} ----------")
        # 提取单标的收盘价序列
        close_series = price_df[ticker]
        ret = simple_return(close_series).dropna()
        logger.info(f"{ticker} 有效收益率样本量：{len(ret)}")

        # 波动率计算
        #当前 ret 为简单收益率；EWMA、GARCH、建模优先使用对数收益率，这里只做简单计算对比
        vol_roll = rolling_volatility(ret, window=ROLLING_WINDOW_VAR)
        vol_ewma = riskmetrics_ewma_vol(ret)
        vol_garch, garch_res = garch11_volatility(ret)
        vol_plot_data = {
        "滚动波动率": vol_roll,
        "EWMA RiskMetrics": vol_ewma,
        "GARCH(1,1)": vol_garch
        }

        # 静态历史 VaR、ES
        var_h, es_h = var_es_historical(ret, conf_level=CONF_LEVEL_95)
        logger.info(f"{ticker} 历史模拟 VaR: {var_h:.4f}, ES: {es_h:.4f}")

        # 滚动 VaR + Kupiec 回测
        var_roll, es_roll = rolling_hist_var_es(
            ret, window=ROLLING_WINDOW_VAR, conf_level=CONF_LEVEL_95
        )
        loss = -ret
        backtest_res = kupiec_test(loss, var_roll, p_tail=P_TAIL_95)

        # 绘图：文件名带上标的，防止覆盖


        # 只在这里建目录，一次就够
        os.makedirs(PATH_CHARTS, exist_ok=True)

        chart_names = {
            "ret": f"{ticker}_return.png",
            "vol": f"{ticker}_vol_compare.png",
            "var": f"{ticker}_var_backtest.png"
        }
        plot_return_series(ret, save_name=chart_names["ret"])
        plot_volatility_compare(vol_plot_data, save_name=chart_names["vol"])
        plot_var_backtest(loss=loss, var_roll=var_roll, save_name=chart_names["var"])

        # 保存该标的汇总指标
        stat_sum = {
            "收益率均值": ret.mean(),
            "收益率标准差": ret.std(),
            "历史VaR": var_h,
            "历史ES": es_h,
            "Kupiec结果": backtest_res
        }
        all_results[ticker] = {
            "stat": stat_sum,
            "charts": chart_names,
            "ret": ret,
            "var_roll": var_roll
        }

    logger.info("===== 全部标的计算完成，生成汇总报告 =====")
    # 汇总写入 markdown 报告
    for ticker, item in all_results.items():
        stat = item["stat"]
        kupiec_res = stat.pop("Kupiec结果")
        write_equity_risk_md(
            stat_summary=stat,
            kupiec_result=kupiec_res,
            chart_names=list(item["charts"].values()),
            out_name=f"{ticker}_risk_report.md"
        )

    logger.info("===== 权益风险指标计算结束 =====")
