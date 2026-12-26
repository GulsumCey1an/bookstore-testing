"""Runs the demo tests in a random order. The seed is printed for replay."""
import os
import random

SEED = int(os.environ.get("ORDER_SEED") or random.randrange(10**6))


def pytest_report_header(config):
    return f"ORDER_SEED={SEED}"


def pytest_collection_modifyitems(items):
    random.Random(SEED).shuffle(items)
