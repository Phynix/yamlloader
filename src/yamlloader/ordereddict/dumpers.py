"""Dumpers for `:py:class:~collections.OrderedDict`."""

from __future__ import annotations

from collections import OrderedDict

import yaml

from .. import settings

__all__ = []


def represent_ordereddict(self, data):
    """

    Parameters
    ----------
    data : dict, OrderedDict

    Returns
    -------
    mapping
    """
    return self.represent_mapping("tag:yaml.org,2002:map", data.items())


class OrderedDumperMixin:
    def __init__(self, *args, **kwargs):
        sub_doc = self.__doc__
        if sub_doc is None:
            sub_doc = ""
        self.__doc__ = """Dump :py:class:~`collections.OrderedDict` and :py:class:`dict` (py37+)
        to YAML preserving the order."""
        self.__doc__ += sub_doc
        super().__init__(*args, **kwargs)
        self.add_representer(OrderedDict, type(self).represent_ordereddict)

    represent_ordereddict = staticmethod(represent_ordereddict)


doc_extension_Cversion = """

    The C version is preferable over the non-C version as they
    do equivalent things while the C version is faster.
    """


class Dumper(OrderedDumperMixin, yaml.Dumper):
    pass


class SafeDumper(OrderedDumperMixin, yaml.SafeDumper):
    __doc__ = """
    """


_HAS_C_DUMPER = hasattr(yaml, "CDumper")
_HAS_C_SAFE_DUMPER = hasattr(yaml, "CSafeDumper")


class CDumper(OrderedDumperMixin, yaml.CDumper if _HAS_C_DUMPER else yaml.Dumper):
    __doc__ = doc_extension_Cversion

    def __init__(self, *args, **kwargs):
        settings.check_c_version("CDumper", available=_HAS_C_DUMPER)
        super().__init__(*args, **kwargs)


class CSafeDumper(OrderedDumperMixin, yaml.CSafeDumper if _HAS_C_SAFE_DUMPER else yaml.SafeDumper):
    __doc__ = doc_extension_Cversion

    def __init__(self, *args, **kwargs):
        settings.check_c_version("CSafeDumper", available=_HAS_C_SAFE_DUMPER)
        super().__init__(*args, **kwargs)