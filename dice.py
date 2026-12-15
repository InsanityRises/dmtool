import random
from constants import STATS, MIN_TOTAL, MAX_TOTAL

def d4(count=1):
    return [random.randint(1,4) for _ in range(count)]
def d6(count=1):
    return [random.randint(1,6) for _ in range(count)]
def d8(count=1):
    return [random.randint(1,8) for _ in range(count)]
def d10(count=1):
    return [random.randint(1,10) for _ in range(count)]
def d12(count=1):
    return [random.randint(1,12) for _ in range(count)]
def d20(count=1):
    return [random.randint(1,20) for _ in range(count)]
def d100(count=1):
    return [random.randint(1,100) for _ in range(count)]

def ability_scores():
    rolls = d6(4)
    dropped_die = min(rolls)
    total = sum(rolls) - dropped_die
    return total

def roll_ability_scores(benchmark=MIN_TOTAL):
    if benchmark < MIN_TOTAL or benchmark > MAX_TOTAL:
        raise ValueError(f"{benchmark} is out of range. Please use a total between {MIN_TOTAL} and {MAX_TOTAL}")
    total = 0
    while total < benchmark:
        total = 0
        scores = {}
        for stat in STATS:
            score = ability_scores()
            scores[stat] = score
            total += score
    return scores


