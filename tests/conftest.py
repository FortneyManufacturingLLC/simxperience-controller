# SPDX-License-Identifier: GPL-3.0-only
"""Shared, session-scoped geometry fixtures (the CAD build is the slow part)."""
from __future__ import annotations

import pytest

from simxperience_controller.model import build_assembly, build_instances
from simxperience_controller.params import SPEC, VARIANTS


@pytest.fixture(scope="session")
def variant_instances():
    return {v: build_instances(SPEC, v) for v in VARIANTS}


@pytest.fixture(scope="session")
def variant_assemblies():
    return {v: build_assembly(SPEC, v) for v in VARIANTS}


@pytest.fixture(scope="session")
def accuforce_parts(variant_instances):
    return {inst.group: inst.body for inst in variant_instances["accuforce"]}
