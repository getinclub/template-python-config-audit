"""Run the offline config audit and compare it to a frozen expected report."""
import json

from audit import audit_config

LAYERS = {
    "job": {"max_retries": 0, "review_enabled": False},
    "base": {"max_retries": 3, "review_enabled": True, "queue_label": "slow"},
    "environment": {"queue_label": None},
}
TRUSTED = {
    "max_retries": {"state": "set", "value": 0, "source": "job"},
    "review_enabled": {"state": "set", "value": False, "source": "job"},
    "queue_label": {"state": "cleared", "value": None, "source": "environment"},
}


def main():
    observed = audit_config(LAYERS)
    mismatches = sum(observed[key] != expected for key, expected in TRUSTED.items())
    print(json.dumps({"case": "synthetic settings review", "fields_reviewed": len(TRUSTED),
                      "mismatches": mismatches, "observed": observed, "trusted": TRUSTED}, indent=2))
    return int(mismatches != 0)


if __name__ == "__main__":
    raise SystemExit(main())
