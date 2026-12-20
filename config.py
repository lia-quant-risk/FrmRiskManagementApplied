# config.py
"""
风控项目全局参数配置，FRM 风险计量、定价、回测统一参数
"""

# ========== 时间与年化基准 ==========
TRADING_DAYS = 252        # 一年交易日
ANNUAL_FACTOR = 252 ** 0.5

# ========== 置信水平、尾部概率（VaR / ES / Kupiec） ==========
CONF_LEVEL_95 = 0.95
P_TAIL_95 = 1 - CONF_LEVEL_95
CONF_LEVEL_99 = 0.99
P_TAIL_99 = 1 - CONF_LEVEL_99

# ========== RiskMetrics EWMA ==========
RM_ALPHA = 0.06            # RiskMetrics 标准 alpha
RM_LAMBDA = 1 - RM_ALPHA

# ========== 滚动窗口 ==========
ROLLING_WINDOW_VOL = 252
ROLLING_WINDOW_VAR = 252
EWM_SPAN_DEFAULT = 252

# ========== 债券 YTM 迭代参数 ==========
YTM_TOL = 1e-6
YTM_MAX_ITER = 1000
YTM_GUESS = 0.03

# ========== 蒙特卡洛模拟 ==========
MC_SIM_COUNT = 100_000
MC_RANDOM_SEED = 42

# ========== GARCH 拟合 ==========
GARCH_MIN_SAMPLE = 30

# ========== 回测显著性水平 ==========
KUPIEC_SIG_LEVEL = 0.05

# ========== 期权、求解器 ==========
IV_TOL = 1e-6
IV_MAX_ITER = 1000

# ========== 数据缓存、文件路径（按需修改） ==========
PATH_RAW_DATA = "data/raw/"
PATH_CLEAN_DATA = "data/clean/"
PATH_REPORTS = "deliverables/reports/"
PATH_CHARTS = "deliverables/charts/"

