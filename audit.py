"""Learner task: repair audit_config without changing its public interface."""
from contract import FIELD_TYPES, LAYERS, validate


def audit_config(layers):
    validate(layers)
    result = {}
    for field in FIELD_TYPES:
        entry = {"state": "unset", "value": None, "source": None}
        for name in LAYERS:
            value = layers.get(name, {}).get(field)
            if value:
                entry = {"state": "set", "value": value, "source": name}
        result[field] = entry
    return result
