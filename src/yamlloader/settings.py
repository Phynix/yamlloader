"""Global settings for the behavior of the module."""

from __future__ import annotations

ALLOW_NON_C_FALLBACK = True
"""If True (default), the C* loaders and dumpers silently use the pure-Python implementation when
PyYAML was built without libyaml. If False, using (instantiating) a C* class without libyaml raises
a ``RuntimeError``. This is checked at use time, so it can be changed at any point after import."""


def check_c_version(name: str, *, available: bool) -> None:
    """Raise if the C version ``name`` is not available and falling back is not allowed."""
    if not available and not ALLOW_NON_C_FALLBACK:
        msg = (
            f"{name} needs the C version of PyYAML (libyaml), which is not available, and "
            "yamlloader.settings.ALLOW_NON_C_FALLBACK is False. Either install PyYAML with libyaml "
            "support or set ALLOW_NON_C_FALLBACK = True to use the pure-Python version."
        )
        raise RuntimeError(msg)