# config.py
"""
风控项目全局参数配置，FRM 风险计量、定价、回测统一参数
"""

# ========== 时间与年化基准 ==========
TRADING_DAYS = 252        # 一年交易日数量，A股常用假设
ANNUAL_FACTOR = 252 ** 0.5 # 年化因子，波动率年化：日波动率 × √252

# ========== 置信水平、尾部概率（VaR / ES / Kupiec） ==========
CONF_LEVEL_95 = 0.95      # 95%置信水平
P_TAIL_95 = 1 - CONF_LEVEL_95 # 对应尾部概率 5%
CONF_LEVEL_99 = 0.99      # 99%置信水平
P_TAIL_99 = 1 - CONF_LEVEL_99 # 对应尾部概率 1%

# ========== RiskMetrics EWMA ==========
RM_ALPHA = 0.06            # RiskMetrics 标准 α
RM_LAMBDA = 1 - RM_ALPHA   # 衰减系数 λ=0.94，RiskMetrics 经典值

# ========== 滚动窗口 ==========
ROLLING_WINDOW_VOL = 252   # 滚动波动率窗口，252个交易日
ROLLING_WINDOW_VAR = 252   # 滚动VaR计算窗口
EWM_SPAN_DEFAULT = 252     # EWMA 指数加权默认跨度

# ========== 债券 YTM 迭代参数 ==========
YTM_TOL = 1e-6             # YTM 迭代收敛容忍误差
YTM_MAX_ITER = 1000        # YTM 最大迭代次数，防止死循环
YTM_GUESS = 0.03           # YTM 求解初始猜测值 3%

# ========== 蒙特卡洛模拟 ==========
MC_SIM_COUNT = 100_000     # 蒙特卡洛模拟路径数量
MC_RANDOM_SEED = 42        # 随机种子，固定结果可复现

# ========== GARCH 拟合 ==========
GARCH_MIN_SAMPLE = 30      # 拟合GARCH最少需要的样本量

# ========== 回测显著性水平 ==========
KUPIEC_SIG_LEVEL = 0.05    # Kupiec检验显著性水平 5%

# ========== 期权、求解器 ==========
IV_TOL = 1e-6              # 隐含波动率迭代收敛精度
IV_MAX_ITER = 1000         # 隐含波动率最大迭代次数

# ========== 数据缓存、文件路径（按需修改） ==========
PATH_RAW_DATA = "data/raw/"       # 原始行情数据存放目录
PATH_CLEAN_DATA = "data/clean/"   # 清洗后数据存放目录
PATH_REPORTS = "deliverables/reports/" # 报告输出目录
PATH_CHARTS = "deliverables/charts/"   # 图表图片输出目录
