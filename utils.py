# utils.py
"""
通用工具集合
包含日期处理、文件IO、日志、数学统计、数据校验
适配风控/量化项目，FRM 练习管线使用
"""
import os
import logging
import numpy as np
import pandas as pd
from datetime import datetime, timedelta


# ====================== date helper 日期工具 ======================
def str_to_date(s: str, fmt: str = "%Y-%m-%d") -> datetime:
    """
    日期字符串转为 datetime 对象
    :param s: 日期字符串，例如 "2026-12-19"
    :param fmt: 日期格式
    :return: datetime 日期对象
    """
    return datetime.strptime(s, fmt)


def date_to_str(dt: datetime, fmt: str = "%Y-%m-%d") -> str:
    """
    datetime 对象转为日期字符串
    :param dt: datetime 对象
    :param fmt: 输出格式
    :return: 格式化后的日期字符串
    """
    return dt.strftime(fmt)


def next_day_str(date_str: str) -> str:
    """
    输入日期字符串，返回后一天的日期字符串
    常用于增量拉取数据：本地最新日期 + 1 作为起始时间
    :param date_str: 原日期字符串
    :return: 下一天日期字符串
    """
    dt = str_to_date(date_str)
    return date_to_str(dt + timedelta(days=1))


# ====================== file io 文件读写工具 ======================
def ensure_dir(path: str):
    """
    如果文件夹不存在，自动创建目录
    :param path: 文件/文件夹路径
    """
    if os.path.isdir(path):
        dir_path = path
    else:
        dir_path = os.path.dirname(path)
    if dir_path and not os.path.exists(dir_path):
        os.makedirs(dir_path, exist_ok=True)


def save_df_csv(df: pd.DataFrame, path: str, mode="a"):
    """
    将 DataFrame 保存为 csv，支持追加模式
    追加时校验列名一致，文件不存在才写表头
    :param df: 待保存数据表
    :param path: 保存路径
    :param mode: 写入模式，'a' 追加，'w' 覆盖
    """
    ensure_dir(path)
    file_exists = os.path.exists(path)

    if mode == "a" and file_exists:
        existing = pd.read_csv(path, nrows=0)
        if not df.columns.equals(existing.columns):
            raise ValueError("追加失败：列名和已有文件不一致")
        
    # 文件存在就不重复写表头
    header = not file_exists or mode == "w"
    df.to_csv(path, mode=mode, header=header, index=False)


def save_df_parquet(df: pd.DataFrame, path: str):
    """
    保存为 parquet，适合量大的行情数据，读写更快、压缩更好
    :param df: 数据表
    :param path: 保存路径
    """
    ensure_dir(path)
    df.to_parquet(path, index=False)


def load_df_csv(path: str) -> pd.DataFrame:
    """
    读取 csv 文件返回 DataFrame
    :param path: 文件路径
    :return: DataFrame
    """
    return pd.read_csv(path)


def load_df_parquet(path: str) -> pd.DataFrame:
    """
    读取 parquet 文件返回 DataFrame
    :param path: 文件路径
    :return: DataFrame
    """
    return pd.read_parquet(path)


# ====================== logger 日志工具 ======================
def get_logger(name: str = "risk_pipeline", log_file: str = None) -> logging.Logger:
    """
    获取统一日志实例，避免重复添加 handler
    输出格式：时间 - 日志级别 - 信息
    :param name: 日志名称
    :param log_file: 日志文件路径，None 只控制台输出
    :return: logger 对象
    """
    logger = logging.getLogger(name)
    # 如果已经存在 handler，直接返回，防止重复打印
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    # 日志格式
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

    # 控制台输出
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    if log_file is not None:
        ensure_dir(log_file)
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


# ====================== math helper 数学&统计工具 ======================
def log_return(price_series: pd.Series) -> pd.Series:
    """
    对数收益率：ln(Pt / Pt-1)
    时间序列常用，连续复利
    :param price_series: 价格序列
    :return: 对数收益率，自动删除第一条 NaN
    """
    if price_series.empty:
        raise ValueError("价格序列为空")
    return np.log(price_series / price_series.shift(1)).dropna()


def simple_return(price_series: pd.Series) -> pd.Series:
    """
    简单收益率：Pt / Pt-1 - 1
    离散收益率，实务也经常使用
    :param price_series: 价格序列
    :return: 简单收益率，自动删除第一条 NaN
    """
    if price_series.empty:
        raise ValueError("价格序列为空")
    return (price_series / price_series.shift(1) - 1).dropna()


def annualize_vol(daily_vol, annual_days=252):
    """
    日波动率 → 年化波动率
    :param daily_vol: 日波动率
    :param annual_days: 一年交易日数量，默认 252
    :return: 年化波动率
    """
    return daily_vol * np.sqrt(annual_days)


def deannualize_vol(annual_vol, annual_days=252):
    """
    年化波动率 → 日波动率
    :param annual_vol: 年化波动率
    :param annual_days: 一年交易日数量，默认 252
    :return: 日波动率
    """
    return annual_vol / np.sqrt(annual_days)


# ====================== valid check 数据校验工具 ======================
def max_null_ratio(df: pd.DataFrame) -> float:
    """
    计算所有列中最大缺失率，用来判断数据脏的程度
    :param df: 数据表
    :return: 最大缺失比例（0~1）
    """
    if df.empty:
        return 1.0
    null_count = df.isnull().sum()
    max_null = null_count.max()
    return float(max_null / len(df))


def check_duplicate(df: pd.DataFrame, subset=None) -> int:
    """
    统计重复行数
    :param df: 数据表
    :param subset: 指定列判断重复，None 代表整行
    :return: 重复记录数量
    """
    if df.empty:
        return 0
    return int(df.duplicated(subset=subset).sum())


def check_cov_positive_definite(cov: np.ndarray) -> bool:
    """
    判断协方差矩阵是否正定
    组合方差计算要求协方差矩阵正定，Cholesky 分解检验
    :param cov: 协方差矩阵
    :return: True 正定，False 非正定
    """
    if cov.ndim != 2 or cov.shape[0] != cov.shape[1]:
        return False
    try:
        np.linalg.cholesky(cov)
        return True
    except np.linalg.LinAlgError:
        return False
