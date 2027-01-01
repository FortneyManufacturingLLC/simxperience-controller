# SPDX-License-Identifier: GPL-3.0-only
"""Shared, session-scoped geometry fixtures (the CAD build is the slow part)."""
from __future__ import annotations

import pytest
from build123d import Compound

from simxperience_controller.body import build_head_instances
from simxperience_controller.params import SPEC


@pytest.fixture(scope="session")
def controller_instances():
    return build_head_instances(SPEC)


@pytest.fixture(scope="session")
def controller_assembly(controller_instances):
    return Compound(
        children=[inst.body for inst in controller_instances], label="simxperience-controller"
    )


@pytest.fixture(scope="session")
def shell(controller_instances):
    return controller_instances[0].body
