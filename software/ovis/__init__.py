"""OVIS-1 camera host/dashboard package.

Core modules (protocol, controller_model, tracking, calibration, logger,
sounds, sim) use the Python standard library only.  Optional hardware/UI
modules (detector, dashboard) import OpenCV, MediaPipe, numpy and PySide6
lazily so this package and its tests work without them installed.
"""

__version__ = "0.1.0"
