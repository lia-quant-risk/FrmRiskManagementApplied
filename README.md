```markdown
# FRM 金融风控 Python Project

## 项目简介
基于 FRM 一级定量知识搭建的金融风险分析管线，实现行情获取、数据清洗、统计检验、波动率建模、VaR / ES、回测、债券与衍生品定价、可视化、自动报告与风险预警输出。项目重心为风险逻辑校验、数据质量审查、模型假设检验，用于风险计量与模型验证练习。

## 目录结构
```
- `data/`
  - `raw`：原始行情缓存
  - `clean`：清洗后标准化数据
- `deliverables/`
  - `charts`：输出图表
  - `reports`：markdown 报告、风险预警清单
- `src/`
  - `config.py` 全局参数
  - `utils.py` 通用工具
  - `visualization.py` 绘图
  - `report.py` 报告生成
  - `data_loader/` 行情拉取与校验
  - `indicator_calc/` 各个风控指标计算脚本
- `main/`：三条主执行入口
- `requirements.txt`
- `README.md`
```

## 环境安装
```bash
# 创建虚拟环境
python -m venv .venv
# Windows PowerShell 激活
.venv\Scripts\Activate.ps1
# 安装依赖
pip install -r requirements.txt
```

## 运行方式
在项目根目录以模块方式运行，保证导入路径正常
```bash
# 数据拉取与数据质量校验
python -m src.main.main_fetch_validate

# 权益风险计量、绘图、报告、风险预警
python -m src.main.main_equity_risk

# 固收与衍生品定价估值报告
python -m src.main.main_fixed_deriv
```

## 功能清单
- 数据源：本地 parquet 缓存，多数据源切换，避免重复请求
- 数据校验：缺失率、重复记录、协方差矩阵正定检查
- 收益率：简单收益率、对数收益率
- 波动率：滚动波动率、RiskMetrics EWMA、GARCH
- 风险计量：历史模拟 VaR / ES、滚动 VaR、Kupiec 回测
- 时间序列：平稳性检验、自相关、残差诊断
- 债券：现金流折现定价、YTM、久期、凸度、DV01
- 衍生品：BS 期权定价、Black76、隐含波动率、希腊字母
- 交付物：时序图表、风险回测图、Markdown 分析报告、结构化风险预警清单

## 风险预警机制
自动生成 risk_warning.md，识别异常项：
- 数据缺失、脏数据、异常价格
- 模型拟合不收敛、样本量不足
- VaR 回测突破异常，检验不通过
- 定价求解不收敛、参数异常

## 边界说明
- 计算范围限定 FRM 一级内容
- 仅用于学习演示，不构成投资建议
- 为练习项目，非生产级风控系统

## 后续扩展
- 蒙特卡洛 VaR
- 压力测试模块
- 多资产组合风险计算
- 补充更多回测统计指标