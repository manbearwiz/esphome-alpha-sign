"""Alpha sign protocol helpers (header only).

Loading this component (`alpha_sign:` in YAML) makes the `alpha_sign::` functions in
alpha_sign.h available to lambdas. See esphome/alpha-sign.yaml for a full device.
"""

import esphome.config_validation as cv

CODEOWNERS = []
DEPENDENCIES = ["uart"]

CONFIG_SCHEMA = cv.Schema({})


async def to_code(config):
    pass
