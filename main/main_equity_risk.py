# main_equity_risk.py
"""
权益方向：收益率、波动率、VaR ES、回测
依赖：01_stats_basic, 02_ts_analysis, volatility.py, VaR_ES.py
"""
import pandas as pd
from config import ROLLING_WINDOW_VAR, CONF_LEVEL_95, P_TAIL_95
from utils import get_logger, load_df_parquet, simple_return
from src.volatility import rolling_volatility, riskmetrics_ewma_vol, garch11_volatility
from src.VaR_ES import var_es_historical, rolling_hist_var_es, kupiec_test

logger = get_logger("equity_risk")

if __name__ == "__main__":
    logger.info("===== 权益风险指标计算开始 =====")
    df = load_df_parquet("data/raw/market_raw.parquet")
    df = df.dropna(subset=["close"])

    ret = simple_return(df["close"])
    logger.info(f"有效收益率样本量：{len(ret)}")

    # 波动率
    vol_roll = rolling_volatility(ret, window=ROLLING_WINDOW_VAR)
    vol_ewma = riskmetrics_ewma_vol(ret)
    vol_garch, garch_res = garch11_volatility(ret)

    # 单点 VaR ES
    var_h, es_h = var_es_historical(ret, conf_level=CONF_LEVEL_95)
    logger.info(f"历史模拟 VaR: {var_h:.4f}, ES: {es_h:.4f}")

    # 滚动 VaR + 回测
    var_roll, es_roll = rolling_hist_var_es(ret, window=ROLLING_WINDOW_VAR, conf_level=CONF_LEVEL_95)
    loss = -ret
    backtest_result = kupiec_test(loss, var_roll, p_tail=P_TAIL_95)
    logger.info(f"Kupiec 回测结果：{backtest_result}")

    logger.info("===== 权益风险指标计算结束 =====")

from visualization import plot_return_series, plot_volatility_compare, plot_var_backtest
from report import write_equity_risk_md

stat_sum = {
    "收益率均值": ret.mean(),
    "收益率标准差": ret.std(),
    "历史VaR": var_h,
    "历史ES": es_h
}
vol_plot_data = {
    "滚动波动率": vol_roll,
    "EWMA RiskMetrics": vol_ewma,
    "GARCH(1,1)": vol_garch
}
plot_return_series(ret)
plot_volatility_compare(vol_plot_data)
plot_var_backtest(loss=-ret, var_roll=var_roll)

write_equity_risk_md(
    stat_summary=stat_sum,
    kupiec_result=backtest_result,
    chart_names=["return_series.png", "vol_compare.png", "var_backtest.png"]
)
