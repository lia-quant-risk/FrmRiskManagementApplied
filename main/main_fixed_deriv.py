# main_fixed_deriv.py
"""
固收 + 衍生品估值方向：债券、久期、期权、希腊字母
依赖：03_futures, 04_options, 05_bonds
"""
from utils import get_logger
from src.bonds import bond_price, ytm, duration_convexity
from src.options import bs_price, black76, greeks

logger = get_logger("fixed_deriv")

if __name__ == "__main__":
    logger.info("===== 固收与衍生品估值计算开始 =====")

    # 债券示例，和你 05_bonds 函数签名对齐
    cash_flows = [5, 5, 5, 105]
    rates = [0.03, 0.032, 0.035, 0.038]
    px = bond_price(cash_flows, rates)
    y = ytm(cash_flows, price=px)
    dur, conv = duration_convexity(cash_flows, rates)
    logger.info(f"债券价格: {px:.4f}, YTM: {y:.4f}")
    logger.info(f"麦考利久期: {dur:.4f}, 凸度: {conv:.4f}")

    # BS 期权示例，对齐 04_options
    S = 100
    K = 100
    T = 1
    r = 0.03
    sigma = 0.2
    call_p = bs_price(S, K, T, r, sigma, option_type="call")
    g = greeks(S, K, T, r, sigma)
    logger.info(f"Call 价格: {call_p:.4f}")
    logger.info(f"Greeks: {g}")

    logger.info("===== 固收与衍生品估值计算结束 =====")
