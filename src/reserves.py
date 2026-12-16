import numpy as np


def stressed_haircut(tranche, stress):
    return min(1.0, tranche["haircut"] + tranche["reflexive"] * stress)


def sell_proceeds(face, haircut, impact):
    # Linear impact: the k-th unit sold fetches (1 - haircut - impact * k),
    # so proceeds are the integral of that price.
    return face * (1.0 - haircut) - 0.5 * impact * face**2


def max_useful_face(haircut, impact):
    # Past this point, selling more lowers total proceeds.
    return np.inf if impact == 0 else (1.0 - haircut) / impact


def face_to_raise(cash, haircut, impact):
    if impact == 0:
        return cash / (1.0 - haircut)
    a = 1.0 - haircut
    return (a - np.sqrt(a**2 - 2.0 * impact * cash)) / impact


def raise_cash(holdings, tranches, day, cash_needed, stress):
    """Sell tranches in order to pay cash_needed. Returns (holdings, shortfall)."""
    holdings = holdings.copy()
    for k, tranche in enumerate(tranches):
        if cash_needed <= 0:
            break
        if day < tranche["delay"] or holdings[k] <= 0:
            continue
        haircut = stressed_haircut(tranche, stress)
        if haircut >= 1.0:
            continue
        sellable = min(holdings[k], max_useful_face(haircut, tranche["impact"]))
        available = sell_proceeds(sellable, haircut, tranche["impact"])
        if available <= cash_needed:
            cash_needed -= available
            holdings[k] -= sellable
        else:
            holdings[k] -= face_to_raise(cash_needed, haircut, tranche["impact"])
            cash_needed = 0.0
    return holdings, max(cash_needed, 0.0)


def liquidation_value(holdings, tranches, stress):
    # Marked at the zero-volume haircut: what the reserves are worth if sold
    # slowly, which is the relevant bound for the secondary-market price.
    return sum(h * (1.0 - stressed_haircut(tr, stress)) for h, tr in zip(holdings, tranches))


def mica_tranches(supply, deposit_share, n_banks, failed_banks, failed_haircut, tbill, cash):
    """Deposits split equally over n_banks, rest in T-bills; failed banks are frozen."""
    per_bank = supply * deposit_share / n_banks
    tranches = [{"name": f"bank_{i}", "amount": per_bank, **cash} for i in range(n_banks - failed_banks)]
    tranches.append({"name": "tbills", "amount": supply * (1 - deposit_share), **tbill})
    if failed_banks:
        tranches.append({"name": "failed_banks", "amount": per_bank * failed_banks,
                         **cash, "haircut": failed_haircut, "delay": 10_000})
    return tranches
