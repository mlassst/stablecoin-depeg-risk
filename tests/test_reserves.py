import numpy as np

from src.reserves import face_to_raise, raise_cash, sell_proceeds


def tranche(amount, haircut=0.0, impact=0.0, delay=0, reflexive=0.0):
    return {"name": "t", "amount": amount, "haircut": haircut, "impact": impact,
            "delay": delay, "reflexive": reflexive}


def test_face_to_raise_inverts_sell_proceeds():
    face = face_to_raise(3.0, 0.02, 0.01)
    assert np.isclose(sell_proceeds(face, 0.02, 0.01), 3.0)


def test_cash_is_used_before_bonds():
    tranches = [tranche(5.0), tranche(10.0, haircut=0.01)]
    holdings, shortfall = raise_cash(np.array([5.0, 10.0]), tranches, 0, 4.0, 0.0)
    assert shortfall == 0.0
    assert np.allclose(holdings, [1.0, 10.0])


def test_locked_tranche_cannot_be_sold_before_delay():
    tranches = [tranche(1.0), tranche(10.0, delay=3)]
    _, shortfall = raise_cash(np.array([1.0, 10.0]), tranches, 0, 2.0, 0.0)
    assert np.isclose(shortfall, 1.0)
    _, shortfall = raise_cash(np.array([1.0, 10.0]), tranches, 3, 2.0, 0.0)
    assert shortfall == 0.0


def test_reflexive_haircut_reduces_proceeds():
    tranches = [tranche(10.0, reflexive=2.0)]
    _, calm = raise_cash(np.array([10.0]), tranches, 0, 9.0, 0.0)
    _, stressed = raise_cash(np.array([10.0]), tranches, 0, 9.0, 0.3)
    assert calm == 0.0 and stressed > 0.0
