"""Economic sensitivity on the shipped synthetic bids. Keep award rules fixed."""

from copy import deepcopy

from .scoring import build_run


def with_markup(scenario: dict, scale: float) -> dict:
    scaled = deepcopy(scenario)
    for supplier in scaled["suppliers"]:
        initial = supplier.get("defensive_markup_pct", 0.0)
        supplier["defensive_markup_pct"] = round(min(1.0, initial * scale), 6)
    return scaled


def award_changes(scenario: dict, lot_id: str) -> list[dict]:
    """Return the first sampled multiplier in each run of the same award."""
    changes = []
    for step in range(21):
        scale = step / 10
        receipt, _ = build_run(with_markup(scenario, scale), "unsealed")
        lot = next(a for a in receipt["assignments"] if a["lot_id"] == lot_id)
        if not changes or changes[-1]["winner"] != lot["supplier_id"]:
            changes.append({"multiplier": scale, "winner": lot["supplier_id"],
                            "price": lot["cleared_unit_price"], "buyer surplus": lot["buyer_surplus"]})
    return changes
