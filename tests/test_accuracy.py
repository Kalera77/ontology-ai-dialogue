"""Пороговые тесты качества на размеченных наборах фраз."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from evaluate import DEFAULT_DATASET, evaluate  # noqa: E402

HOLDOUT = ROOT / "tests" / "fixtures" / "phrases_holdout.yaml"


@pytest.fixture(scope="module")
def main_metrics():
    return evaluate(DEFAULT_DATASET)


@pytest.fixture(scope="module")
def holdout_metrics():
    return evaluate(HOLDOUT)


def test_main_set_catches_obvious(main_metrics):
    assert main_metrics["must_catch_total"] >= 8
    assert main_metrics["must_catch_recall"] >= 0.9


def test_main_set_precision(main_metrics):
    assert main_metrics["type_precision"] >= 0.85
    assert main_metrics["type_recall"] >= 0.85


def test_main_set_no_false_positives(main_metrics):
    assert main_metrics["false_positives"] == 0


def test_power_layer_on_main_set(main_metrics):
    assert main_metrics["power_accuracy"] >= 0.9


def test_holdout_catches_obvious(holdout_metrics):
    assert holdout_metrics["must_catch_recall"] >= 0.8


def test_holdout_false_positives(holdout_metrics):
    assert holdout_metrics["false_positives"] <= 1


def test_holdout_power(holdout_metrics):
    assert holdout_metrics["power_accuracy"] >= 0.75
