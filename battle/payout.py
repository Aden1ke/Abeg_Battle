from .cards import ATTACK_CARDS, DEFENCE_CARDS

# Rows = attack cards in order, columns = defence cards in order.
GRID = [
    [0, 50, 50, 100],
    [100, 0, 50, 50],
    [50, 100, 0, 50],
    [50, 50, 100, 0],
]

PAYOUT_PERCENT = {
    (a["name"], d["name"]): GRID[i][j]
    for i, a in enumerate(ATTACK_CARDS)
    for j, d in enumerate(DEFENCE_CARDS)
}

def payout(last_card, sibling_card, money):
    percent = PAYOUT_PERCENT[(last_card, sibling_card)]
    owed = money * percent // 100
    if percent < 100:
        owed = owed // 100 * 100
    return owed