"""Logging setup for the desktop application."""
import logging
import os


def configure_logging() -> None:
    """Configure root logging once for GUI and calculation modules."""
    level_name = os.environ.get("MASS_SPEC_LOG", "WARNING").upper()
    level = getattr(logging, level_name, logging.WARNING)
    if logging.getLogger().handlers:
        logging.getLogger().setLevel(level)
        return
    logging.basicConfig(
        level=level,
        format="%(levelname)s %(name)s: %(message)s",
    )