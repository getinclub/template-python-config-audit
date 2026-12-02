import copy
from types import MappingProxyType
import unittest

from audit import audit_config
from contract import FIELD_TYPES
from monitor import LAYERS, TRUSTED


def entry(state, value=None, source=None):
    return {"state": state, "value": value, "source": source}


class ConfigAuditTests(unittest.TestCase):
    def test_monitor_replay(self):
        self.assertEqual(audit_config(LAYERS), TRUSTED)

    def test_unset_all(self):
        report = audit_config({})
        self.assertEqual(tuple(report), tuple(FIELD_TYPES))
        self.assertEqual(report, {name: entry("unset") for name in FIELD_TYPES})

    def test_higher_absence_preserves_source(self):
        report = audit_config({"base": {"queue_label": "base-label"}, "environment": {}, "job": {}})
        self.assertEqual(report["queue_label"], entry("set", "base-label", "base"))

    def test_clear_masks_non_null_lower_value(self):
        report = audit_config({"job": {"queue_label": None}, "base": {"queue_label": "base-label"}})
        self.assertEqual(report["queue_label"], entry("cleared", None, "job"))

    def test_clear_without_lower_value_is_not_unset(self):
        report = audit_config({"environment": {"review_enabled": None}})
        self.assertEqual(report["review_enabled"], entry("cleared", None, "environment"))
        self.assertEqual(report["max_retries"], entry("unset"))

    def test_higher_concrete_restores_clear(self):
        report = audit_config({"job": {"queue_label": "restore"}, "base": {"queue_label": "default"}, "environment": {"queue_label": None}})
        self.assertEqual(report["queue_label"], entry("set", "restore", "job"))

    def test_falsy_override_and_exact_types(self):
        lower = {"max_retries": 4, "review_enabled": True, "queue_label": "base-label"}
        higher = {"max_retries": 0, "review_enabled": False, "queue_label": ""}
        report = audit_config({"job": higher, "base": lower})
        for key, value in higher.items():
            self.assertEqual(report[key], entry("set", value, "job"))
            self.assertIs(type(report[key]["value"]), type(value))

    def test_equal_concrete_values_still_move_provenance(self):
        report = audit_config({"environment": {"max_retries": 2}, "base": {"max_retries": 2}})
        self.assertEqual(report["max_retries"], entry("set", 2, "environment"))

    def test_multiple_clears_choose_actual_winner(self):
        report = audit_config({"job": {"queue_label": None}, "environment": {"queue_label": None}})
        self.assertEqual(report["queue_label"], entry("cleared", None, "job"))

    def test_order_independent_with_environment_winner(self):
        a = {"job": {"review_enabled": True}, "environment": {"queue_label": "fast"}, "base": {"max_retries": 5, "queue_label": "slow"}}
        b = dict(reversed([(name, dict(reversed(tuple(mapping.items())))) for name, mapping in a.items()]))
        expected = {"max_retries": entry("set", 5, "base"), "review_enabled": entry("set", True, "job"), "queue_label": entry("set", "fast", "environment")}
        self.assertEqual(audit_config(a), expected)
        self.assertEqual(audit_config(b), expected)

    def test_fresh_output_and_read_only_input(self):
        original = {"base": {"max_retries": 6}}
        backup = copy.deepcopy(original)
        read_only = MappingProxyType({"base": MappingProxyType(original["base"])})
        report = audit_config(read_only)
        report["max_retries"]["value"] = 999
        report["review_enabled"]["source"] = "base"
        self.assertEqual(audit_config(read_only)["max_retries"], entry("set", 6, "base"))
        self.assertEqual(audit_config({})["review_enabled"], entry("unset"))
        self.assertEqual(len(set(map(id, report.values()))), len(report))
        self.assertEqual(original, backup)

    def test_cannot_hide_invalid_lower_type(self):
        with self.assertRaises(TypeError):
            audit_config({"base": {"max_retries": True}, "job": {"max_retries": 8}})

    def test_bad_value_and_alias_types(self):
        for field, value, error in (("review_enabled", 0, TypeError), ("max_retries", -1, ValueError), ("max_retries", 11, ValueError), ("queue_label", "x"*25, ValueError), ("queue_label", False, TypeError)):
            with self.subTest(field=field, value=value), self.assertRaises(error):
                audit_config({"job": {field: value}})

    def test_unknown_layer_or_field(self):
        for payload in ({"qa": {}}, {"base": {"label": "typo"}}, {"base": {False: None}}):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                audit_config(payload)

    def test_payload_shape_validation(self):
        for payload in (None, [], {"job": []}, {"environment": None}):
            with self.subTest(payload=payload), self.assertRaises(TypeError):
                audit_config(payload)
