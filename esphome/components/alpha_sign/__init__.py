"""Alpha sign protocol helpers for ESPHome lambdas (header only).

Loading this component (`alpha_sign:` in YAML) makes the `alpha_sign::` functions in
alpha_sign.h available to lambdas. See esphome/alpha-sign.yaml for a full device.

The mode, color, tag and icon tables aren't written in C++: to_code() below generates them from the
Python library's src/alpha_sign/codes.py (ESPHome clones this whole repo, so it's always
there) as #defines in the build's defines.h, which alpha_sign.h turns into arrays.
"""

import importlib.util
from pathlib import Path

import esphome.codegen as cg
import esphome.config_validation as cv

CODEOWNERS = []
DEPENDENCIES = ["uart"]

CONFIG_SCHEMA = cv.Schema({})

# esphome/components/alpha_sign/__init__.py -> repo root -> src/alpha_sign/codes.py
_CODES_PY = Path(__file__).resolve().parents[3] / "src" / "alpha_sign" / "codes.py"


def _load_codes():
    # Load the file on its own (not the alpha_sign package, which would need pyserial).
    spec = importlib.util.spec_from_file_location("alpha_sign_codes", _CODES_PY)
    if spec is None or not _CODES_PY.is_file():
        raise cv.Invalid(f"alpha_sign: can't find {_CODES_PY}; use the component from the full repo")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _table(codes):
    # {"rotate": "a", ...} -> C++ initializer {{"rotate", "a"}, ...}; Python strs become C++ string literals.
    return cg.ArrayInitializer(*(cg.ArrayInitializer(name, code) for name, code in codes.items()))


async def to_code(config):
    codes = _load_codes()
    cg.add_define("ALPHA_SIGN_MODES", _table(codes.all_modes()))
    cg.add_define("ALPHA_SIGN_COLORS", _table(codes.COLORS))
    cg.add_define("ALPHA_SIGN_MARKUP", _table(codes.markup()))
    # {"B", "0003000\r..."}: each icon's file label and its pixel rows, each row ending in CR
    # (the Write SMALL DOTS PICTURE format).
    cg.add_define("ALPHA_SIGN_ICONS", _table({label: "".join(row + "\r" for row in rows)
                                              for label, rows in codes.icon_files().items()}))
