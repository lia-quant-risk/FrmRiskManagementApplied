# 强应用系列・第二部分：自动化日线数据管线
# > 对应实盘「数据底座层」：增量更新 + 分层存储
# > 工程化设计：面向对象封装、异常捕获；输出格式与VaR、组合优化下游计算兼容
# > 轻量化落地：基于 baostock 实现
# 每个标的都有两个文件raw_path和clean_path
# 拉取和清洗放一起完成增量更新

import os
from pathlib import Path
import baostock as bs
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Optional


class BaostockDailyPipeline:
    """
    baostock日线数据自动化管线
    功能：增量拉取、分层存储、自动清洗
    目录结构：
    data/
    raw/      # 原始层：接口返回的原始数据，永不修改，重复堆叠，可回溯
    cleaned/  # 清洗层：类型转换、对齐、去重后的标准数据，直接用于计算
    """
    def __init__(self, adjust_flag: str = "2"):
        """
        初始化管线
        :param root_dir: 数据根目录
        :param adjust_flag: 复权方式，2=前复权，1=后复权，3=不复权
        """
        # 找到项目根：向上回溯到 indicator_calc 这一层
        PROJECT_ROOT = Path(__file__).parent.parent
        root_dir = PROJECT_ROOT / "data"

        self.root_dir = root_dir
        self.adjust_flag = adjust_flag
        self.raw_dir = os.path.join(root_dir , "raw")
        self.cleaned_dir = os.path.join(root_dir , "cleaned")
        self._ensure_dirs()

    def _ensure_dirs(self) -> None:
        """创建分层数据目录，不存在则自动新建"""
        for path in [self.raw_dir, self.cleaned_dir]:
            os.makedirs(path, exist_ok=True)

    def _get_last_trade_date(self, ticker_code: str) -> Optional[str]:
        """
        获取本地已存数据的最新交易日，用于增量更新
        :return: 最新日期字符串，无本地文件则返回None
        """
        clean_path = os.path.join(self.cleaned_dir, f"{ticker_code}.csv")
        if not os.path.exists(clean_path):
            return None
        df = pd.read_csv(clean_path, usecols=["date"], parse_dates=["date"])
        if df.empty:
            return None
        return df["date"].max().strftime("%Y-%m-%d")

    def _fetch_raw_data(self, ticker_code: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        调用baostock拉取原始日线数据
        【网络请求说明】单标的一次请求返回全量数据，本地循环读取
        :return: 原始DataFrame（字符串格式，未清洗）
        """
        rs = bs.query_history_k_data_plus(
            code=ticker_code,
            fields="date,open,high,low,close,volume,amount",
            start_date=start_date,
            end_date=end_date,
            frequency="d",
            adjustflag=self.adjust_flag
        )
        data_list = []
        while rs.error_code == "0" and rs.next():
            data_list.append(rs.get_row_data())

        if rs.error_code != "0":
            raise ConnectionError(f"标的{ticker_code}拉取失败：{rs.error_msg}")

        return pd.DataFrame(data_list, columns=["date", "open", "high", "low", "close", "volume", "amount"])

    @staticmethod
    def _clean_data(raw_df: pd.DataFrame) -> pd.DataFrame:
        """
        原始数据清洗：类型转换、去重、排序、空值处理
        输出标准格式：日期索引 + 数值型OHLCV，与所有下游计算兼容
        """
        df = raw_df.copy()
        df["date"] = pd.to_datetime(df["date"])
        numeric_cols = ["open", "high", "low", "close", "volume", "amount"]
        for col in numeric_cols:
            df[col] = pd.to_numeric(df[col], errors="coerce")

        df = df.sort_values("date").drop_duplicates(subset="date", keep="last")
        df[["open", "high", "low", "close"]] = df[["open", "high", "low", "close"]].ffill()
        df["volume"] = df["volume"].fillna(0)
        df = df.set_index("date")
        return df

    def update_ticker(self, ticker_code: str, start_date: str = "2018-01-01") -> Dict:
        """
        更新单个标的：自动判断全量/增量拉取 → 清洗 → 存储
        :return: 更新结果信息
        strftime → 把【时间对象】变成【字符串】format 格式化输出
        strptime → 把【字符串】变回【时间对象】parse 解析
        """
        end_date = datetime.now().strftime("%Y-%m-%d")
        last_local = self._get_last_trade_date(ticker_code)

        if last_local:
            fetch_start = (datetime.strptime(last_local, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
            if fetch_start > end_date:
                return {"status": "skip", "msg": "数据已是最新，无需更新"}
            mode = "append"
        else:
            fetch_start = start_date
            mode = "full"

        try:
            raw_df = self._fetch_raw_data(ticker_code, fetch_start, end_date)
        except Exception as e:
            return {"status": "error", "msg": f"拉取失败：{str(e)}"}

        if raw_df.empty:
            return {"status": "skip", "msg": "无新增数据"}

        clean_new = self._clean_data(raw_df)

        raw_path = os.path.join(self.raw_dir, f"{ticker_code}.csv")
        clean_path = os.path.join(self.cleaned_dir, f"{ticker_code}.csv")

        raw_df.to_csv(raw_path, mode="a", header=not os.path.exists(raw_path), index=False)

        if mode == "append":
            old_clean = pd.read_csv(clean_path, parse_dates=["date"], index_col="date")
            clean_df = pd.concat([old_clean, clean_new]).sort_index()
            clean_df = clean_df[~clean_df.index.duplicated(keep="last")]
        else:
            clean_df = clean_new

        clean_df.to_csv(clean_path)

        return {
            "status": "success",
            "mode": mode,
            "rows_total": len(clean_df)
        }

    def update_all(self, ticker_list: List[str], start_date: str = "2018-01-01") -> None:
        """批量更新所有标的，带登录登出管理"""
        bs.login()
        print("=" * 50)
        print("开始批量更新日线数据...")
        for code in ticker_list:
            res = self.update_ticker(code, start_date)
            status_icon = {"success": "✅", "skip": "⏭️", "error": "❌"}.get(res["status"], "❓")
            print(f"{status_icon} {code}: {res.get('msg', res.get('mode', ''))}")
        bs.logout()
        print("=" * 50)
        print("数据更新完成\n")

    def load_close_matrix(self, ticker_list: List[str]) -> pd.DataFrame:
        """加载收盘价矩阵，对接下游计算"""
        price_dict = {}
        for code in ticker_list:
            path = os.path.join(self.cleaned_dir, f"{code}.csv")
            df = pd.read_csv(path, parse_dates=["date"], index_col="date")
            price_dict[code] = df["close"]
        price_df = pd.DataFrame(price_dict).dropna()
        return price_df

if __name__ == "__main__":
    # 实例化管线
    pipeline = BaostockDailyPipeline(adjust_flag="2")

    # 要更新的标的列表，baostock 格式
    tickers = ["sh.600000", "sz.000001"]

    # 批量增量/全量拉取+清洗落地
    pipeline.update_all(tickers, start_date="2024-01-01")

    # 可选：加载收盘价矩阵，给下游风控计算用
    # price_df = pipeline.load_close_matrix(tickers)
    # print(price_df.head())
