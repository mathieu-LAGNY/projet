"""Ensure the GUI module loads without starting the event loop."""
import interface


def test_interface_exposes_main_entrypoint():
    assert callable(interface.main)