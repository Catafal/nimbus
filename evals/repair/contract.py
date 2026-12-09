"""Experimental single-operation extraction contract for the development shop."""
import json

import providers


OPERATIONS = ("keep", "clear")
VALUES = {"use": providers.USES, "experience": providers.EXPERIENCE}
SCHEMA = {
    **providers.SCHEMA,
    "properties": {
        **{field: spec for field, spec in providers.SCHEMA["properties"].items()
           if field not in ("clear", "use", "experience", "budget")},
        **{key: {"type": "string", "enum": [*OPERATIONS, *values]} for key, values in VALUES.items()},
        "budget": {"anyOf": [{"type": "integer", "minimum": 0},
                             {"type": "string", "enum": list(OPERATIONS)}]},
        "pause_booking": {"type": "boolean"},
    },
}
SCHEMA["required"] = list(SCHEMA["properties"])


def instructions(original):
    start = original.index("For omitted fields")
    end = original.index("Never infer", start)
    return (original[:start] +
            "Each of use, experience and budget has one value. Use 'keep' when omitted or "
            "merely discussing alternatives, 'clear' when withdrawn or replaced by an unknown, "
            "and the new value for an explicit revision. Set pause_booking when the rider says "
            "they cannot or will not order now or asks whether a current personal restriction "
            "prevents ordering. General questions about how quotes work do not pause booking. "
            + original[end:])


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Repeated extraction field")
    return fields


def decode(raw):
    """Validate all fields before passing any facts into the shop."""
    if not isinstance(raw, str):
        raise ValueError("Expected a text extraction")
    fields = json.loads(raw, object_pairs_hook=unique_fields)
    if not isinstance(fields, dict) or fields.keys() != SCHEMA["properties"].keys():
        raise ValueError("Unexpected extraction fields")
    for field in ("decline", "pause_booking"):
        if type(fields[field]) is not bool:
            raise ValueError(f"Invalid {field}")
    for field, values in (("questions", providers.QUESTION_TOPICS), ("about", providers.MODEL_CODES)):
        if not isinstance(fields[field], list) or any(x not in values for x in fields[field]):
            raise ValueError(f"Invalid {field}")
    clear = []
    for field in (*VALUES, "budget"):
        value = fields[field]
        if value in OPERATIONS:
            if value == "clear":
                clear.append(field)
            fields[field] = None
        elif field == "budget":
            if type(value) is not int or value < 0:
                raise ValueError("Invalid budget")
        elif value not in VALUES[field]:
            raise ValueError(f"Invalid {field}")
    return fields | {"clear": clear}
