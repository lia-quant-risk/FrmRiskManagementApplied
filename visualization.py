# visualization.py
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path
from config import PATH_CHARTS
from utils import ensure_dir, get_logger

logger = get_logger("visualization")
plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False


def plot_return_series(ret: pd.Series, save_name: str = "return_series.png"):
    """收益率时序图"""
    ensure_dir(PATH_CHARTS)
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(ret.index, ret.values, linewidth=0.8)
    ax.set_title("日收益率序列")
    ax.set_xlabel("日期")
    ax.set_ylabel("收益率")
    plt.tight_layout()
    out_path = Path(PATH_CHARTS) / save_name
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    logger.info(f"保存收益率图：{out_path}")


def plot_volatility_compare(vol_dict: dict, save_name: str = "vol_compare.png"):
    """多波动率对比：滚动、EWMA、GARCH"""
    ensure_dir(PATH_CHARTS)
    fig, ax = plt.subplots(figsize=(12, 4))
    for name, vol_series in vol_dict.items():
        ax.plot(vol_series.index, vol_series.values, label=name, linewidth=0.8)
    ax.set_title("波动率对比")
    ax.set_xlabel("日期")
    ax.set_ylabel("日波动率")
    ax.legend()
    plt.tight_layout()
    out_path = Path(PATH_CHARTS) / save_name
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    logger.info(f"保存波动率对比图：{out_path}")


def plot_var_backtest(loss: pd.Series, var_roll: pd.Series, save_name: str = "var_backtest.png"):
    """损失 vs 滚动VaR，标记突破点"""
    ensure_dir(PATH_CHARTS)
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(loss.index, loss.values, c="#666666", alpha=0.6, label="损失")
    ax.plot(var_roll.index, var_roll.values, c="#d62728", linewidth=1.2, label="滚动VaR")
    breach = loss > var_roll
    ax.scatter(loss[breach].index, loss[breach].values, c="red", s=12, label="VaR突破")
    ax.set_title("VaR回测：损失与滚动VaR")
    ax.set_xlabel("日期")
    ax.set_ylabel("损失")
    ax.legend()
    plt.tight_layout()
    out_path = Path(PATH_CHARTS) / save_name
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    logger.info(f"保存VaR回测图：{out_path}")
