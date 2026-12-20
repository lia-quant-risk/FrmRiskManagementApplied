# main_fetch_validate.py
"""
数据入口：拉取、缓存、加载、数据质量检查
"""
import pandas as pd
from config import PATH_RAW_DATA
from utils import get_logger, save_df_parquet, load_df_parquet, max_null_ratio, check_duplicate

logger = get_logger("fetch_validate")

# -------- 这里你后续接入 baostock / akshare 的 data_loader --------
def fetch_sample_data():
    # 替换成你自己 data_loader 的拉取函数
    logger.info("模拟行情拉取，后续替换为 akshare / baostock fetcher")
    dates = pd.date_range(start="2023-01-01", end="2025-12-31", freq="B")
    df = pd.DataFrame({
        "date": dates,
        "close": 100 + pd.Series(range(len(dates))).sample(frac=1).values * 0.1
    })
    return df


if __name__ == "__main__":
    logger.info("===== 开始数据获取与校验 =====")
    df_raw = fetch_sample_data()
    logger.info(f"原始数据行数: {len(df_raw)}")

    # 保存原始
    save_df_parquet(df_raw, f"{PATH_RAW_DATA}/market_raw.parquet")
    # 读回校验
    df = load_df_parquet(f"{PATH_RAW_DATA}/market_raw.parquet")

    null_rate = max_null_ratio(df)
    dup_cnt = check_duplicate(df)
    logger.info(f"最大缺失率: {null_rate:.4f}")
    logger.info(f"重复行数: {dup_cnt}")

    if null_rate > 0.1:
        logger.warning("缺失率偏高，需要检查数据源")
    if dup_cnt > 0:
        logger.warning("存在重复记录")

    logger.info("===== 数据校验完成 =====")
