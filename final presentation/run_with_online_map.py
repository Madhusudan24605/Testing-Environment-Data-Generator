"""
run_with_online_map.py

Launches 'final project polstar.py' with the Online map tab added,
WITHOUT editing the main file. Keep these three files in one folder:

    final project polstar.py
    online_map.py
    run_with_online_map.py      <-- run this one
"""

import importlib.util
import sys
from pathlib import Path
from tkinter import ttk

from online_map import MapHub, OnlineMapPanel

MAIN_FILE = Path(__file__).resolve().parent / "final project polstar.py"

spec = importlib.util.spec_from_file_location("emdt_main", MAIN_FILE)
emdt = importlib.util.module_from_spec(spec)
sys.modules["emdt_main"] = emdt          # needed by @dataclass
spec.loader.exec_module(emdt)


def _build_map_panel(self) -> None:
    """Replacement for EMDTApp._build_map_panel: Schematic + Online tabs."""
    self.map_tabs = ttk.Notebook(self.root)
    self.map_tabs.pack(fill="x", padx=12, pady=(4, 0))

    schematic = emdt.MapPanel(
        self.map_tabs, self.theme, on_point_click=self._on_map_point_click
    )
    online = OnlineMapPanel(
        self.map_tabs, self.theme, on_point_click=self._on_map_point_click
    )
    self.map_tabs.add(schematic.frame, text="  Schematic  ")
    self.map_tabs.add(online.frame, text="  Online  ")

    # update / clear / highlight_record go to both maps
    self.map_panel = MapHub(schematic, online)


emdt.EMDTApp._build_map_panel = _build_map_panel

if __name__ == "__main__":
    emdt.main()
