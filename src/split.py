"""Fixed topic split. Every fourth qrels topic in sorted id order is development; the evaluation cohort is a
seeded sample of the remaining topics."""
import random

COHORT_SIZE = 25
COHORT_SEED = 20261202


def _sorted_topics(qrels):
    return sorted(qrels, key=lambda t: (t.split(".")[0], int(t.split(".")[1])))


def split_topics(qrels):
    topics = _sorted_topics(qrels)
    dev = topics[0::4]
    rest = [t for t in topics if t not in set(dev)]
    return dev, rest


def cohort_topics(qrels, n=COHORT_SIZE, seed=COHORT_SEED):
    _, rest = split_topics(qrels)
    return sorted(random.Random(seed).sample(rest, n), key=lambda t: int(t.split(".")[1]))
