"""Provided input validator. Keep it unchanged."""
from collections.abc import Mapping

LAYERS = ("base", "environment", "job")
FIELD_TYPES = {"max_retries": int, "review_enabled": bool, "queue_label": str}


def validate(layers):
    """Validate the whole layer set, including declarations subsequently shadowed."""
    if not isinstance(layers, Mapping):
        raise TypeError("layers must be a mapping")
    if any(type(name) is not str or name not in LAYERS for name in layers):
        raise ValueError("unknown layer")
    for name in LAYERS:
        if name not in layers:
            continue
        values = layers[name]
        if not isinstance(values, Mapping):
            raise TypeError(f"{name}: expected a mapping")
        if any(type(key) is not str or key not in FIELD_TYPES for key in values):
            raise ValueError(f"{name}: unknown field")
        for key, expected in FIELD_TYPES.items():
            if key not in values or values[key] is None:
                continue
            value = values[key]
            if type(value) is not expected:
                raise TypeError(f"{name}.{key}: expected {expected.__name__}")
            if key == "max_retries" and not 0 <= value <= 10:
                raise ValueError(f"{name}.{key}: must be 0..10")
            if key == "queue_label" and len(value) > 24:
                raise ValueError(f"{name}.{key}: at most 24 characters")
