"""Parse and check plugin requirements against the PinPilot host version."""

import re

from packaging.specifiers import InvalidSpecifier, SpecifierSet
from packaging.version import InvalidVersion, Version

from backend.version import APP_VERSION


def parse_requirement(value):
    if isinstance(value, str) and value.strip():
        try:
            requirement = SpecifierSet(value)
            if requirement:
                return requirement
        except InvalidSpecifier:
            pass
    raise ValueError('requires_pinpilot must be a version specifier such as ">=0.2.0,<1.0"')


def compatibility_error(requirement):
    if requirement is None:
        return None
    # Debian CI packages use 0~git.<run>.<attempt>+<sha> for development builds.
    snapshot = re.fullmatch(r"0~git\.(\d+)\.(\d+)\+([a-f0-9]+)", APP_VERSION)
    version = f"0.dev{snapshot[1]}+{snapshot[2]}.{snapshot[3]}" if snapshot else APP_VERSION
    try:
        if requirement.contains(Version(version), prereleases=bool(requirement.prereleases)):
            return None
    except InvalidVersion:
        pass
    return f"Plugin requires PinPilot {requirement}. This instance is running PinPilot {APP_VERSION}."
