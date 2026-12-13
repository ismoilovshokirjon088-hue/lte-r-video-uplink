"""Shared code for the LTE-R onboard video uplink simulation (Telecom 2)."""
import os
os.environ.setdefault("NUMBA_CACHE_DIR", os.path.join(os.path.expanduser("~"), ".cache", "telecom2_numba"))
