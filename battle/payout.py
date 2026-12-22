PAYOUT_PERCENT = {
    # attack: I'll Tell The Group
    ("I'll Tell The Group", "Family Group Is Muted"): 0,
    ("I'll Tell The Group", "Seniority No Be Salary"): 50,
    ("I'll Tell The Group", "I Love You From Afar"): 50,
    ("I'll Tell The Group", "Go And Trek Small"): 100,
    # attack: Biggest Sibling For A Reason
    ("Biggest Sibling For A Reason", "Family Group Is Muted"): 100,
    ("Biggest Sibling For A Reason", "Seniority No Be Salary"): 0,
    ("Biggest Sibling For A Reason", "I Love You From Afar"): 50,
    ("Biggest Sibling For A Reason", "Go And Trek Small"): 50,
    # attack: Love Is Not Enough
    ("Love Is Not Enough", "Family Group Is Muted"): 50,
    ("Love Is Not Enough", "Seniority No Be Salary"): 100,
    ("Love Is Not Enough", "I Love You From Afar"): 0,
    ("Love Is Not Enough", "Go And Trek Small"): 50,
    # attack: My Transport Don Finish
    ("My Transport Don Finish", "Family Group Is Muted"): 50,
    ("My Transport Don Finish", "Seniority No Be Salary"): 50,
    ("My Transport Don Finish", "I Love You From Afar"): 100,
    ("My Transport Don Finish", "Go And Trek Small"): 0,
}


def payout(attack_card, defence_card, money):
    percent = PAYOUT_PERCENT[(attack_card, defence_card)]
    owed = money * percent // 100
    if percent < 100:
        owed = owed // 100 * 100  # round down to the nearest ₦100
    return owed