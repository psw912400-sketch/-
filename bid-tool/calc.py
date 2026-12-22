"""투찰금액 계산과 예정가격 모의추첨. 금액은 원 단위."""
import random
from decimal import Decimal, ROUND_CEILING


def floor_price(planned, rate_pct, a_value=0):
    """낙찰하한가 = (예정가격 - A값) x 낙찰하한율 + A값, 원 미만 올림."""
    planned, a_value = Decimal(str(planned)), Decimal(str(a_value))
    rate = Decimal(str(rate_pct)) / 100
    return int(((planned - a_value) * rate + a_value).to_integral_value(ROUND_CEILING))


def validate(base, rate_pct, a_value, low_pct, high_pct):
    if base <= 0:
        raise ValueError("기초금액을 입력하세요.")
    if not 50 <= rate_pct <= 100:
        raise ValueError("낙찰하한율은 50~100 사이로, 공고문에 적힌 값을 입력하세요.")
    if not 0 <= a_value < base:
        raise ValueError("A값은 0 이상이고 기초금액보다 작아야 합니다.")
    if not -10 <= low_pct < high_pct <= 10:
        raise ValueError("예비가격 범위를 확인하세요. 예: -2 와 2, 또는 -3 과 3")


def simulate(base, low_pct, high_pct, trials=20000, seed=1):
    """복수예비가격 15개(구간별 1개)를 만들고 4개를 뽑아 평균낸 예정가격 표본(오름차순).

    실제 추첨을 흉내낸 근사치이며, 특정 공고의 예정가격을 예측하지 않는다.
    """
    rng = random.Random(seed)
    low = base * (1 + low_pct / 100)
    step = base * (high_pct - low_pct) / 100 / 15
    out = []
    for _ in range(trials):
        prices = [low + step * (i + rng.random()) for i in range(15)]
        out.append(sum(rng.sample(prices, 4)) / 4)
    out.sort()
    return out


def analyze(base, rate_pct, a_value=0, low_pct=-2, high_pct=2):
    validate(base, rate_pct, a_value, low_pct, high_pct)
    samples = simulate(base, low_pct, high_pct)
    rows = []
    # 통과확률 p: 추첨된 예정가격의 하한가 이상이 될 확률
    for p in (20, 30, 40, 50, 60, 70, 80, 95):
        planned = samples[min(len(samples) - 1, int(len(samples) * p / 100))]
        bid = floor_price(round(planned), rate_pct, a_value)
        rows.append({"pass_pct": p, "bid": bid, "bid_rate": round(bid / base * 100, 3)})
    return {"center": floor_price(base, rate_pct, a_value), "rows": rows}
