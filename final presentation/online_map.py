"""
online_map.py — online map add-on for EMDT Test Data Generator

Put this file next to your main script. It provides:

  OnlineMapPanel : a real online map (OpenStreetMap or Google tiles) inside Tkinter,
                   plus an "Open in Google Maps" browser button.
  MapHub         : tiny wrapper that forwards update/clear/highlight_record to
                   several map panels at once (schematic + online), so the rest of
                   EMDTApp does not need to change.

Requires:  pip install tkintermapview
If the package is missing, the panel shows an install hint and the
schematic map keeps working normally.
"""

from __future__ import annotations

import tkinter as tk
import webbrowser
from collections.abc import Callable
from typing import Any

try:
    import tkintermapview
    _MAPVIEW_AVAILABLE = True
except ImportError:
    _MAPVIEW_AVAILABLE = False

Record = dict[str, Any]

_OSM_TILES = "https://a.tile.openstreetmap.org/{z}/{x}/{y}.png"
_GOOGLE_TILES = "https://mt0.google.com/vt/lyrs=m&hl=en&x={x}&y={y}&z={z}"


class OnlineMapPanel:
    """Online map with the same public API as MapPanel."""

    MAX_DRAWN = 300          # markers/paths drawn at once (keeps the UI fast)
    FINLAND_CENTER = (64.5, 26.0)

    def __init__(
        self,
        parent: tk.Widget,
        theme: Any,
        on_point_click: Callable[[str], None] | None = None,
    ) -> None:
        self.theme = theme
        self._on_point_click = on_point_click
        t = theme

        self._records: list[Record] = []
        self._mode: str | None = None          # "point" | "trip" | None
        self._selected: Record | None = None
        self._hl_markers: list[Any] = []
        self._needs_fit = False
        self._using_google = False

        self.frame = tk.LabelFrame(
            parent, text=" Online Map ", bg=t.panel, fg=t.accent,
            font=t.font_small_bold, bd=1, relief="flat",
        )

        if not _MAPVIEW_AVAILABLE:
            self._map = None
            tk.Label(
                self.frame,
                text="Online map needs:  pip install tkintermapview",
                bg=t.panel, fg=t.muted, font=t.font_small, pady=30,
            ).pack(fill="both", expand=True)
            return

        toolbar = tk.Frame(self.frame, bg=t.panel)
        toolbar.pack(fill="x", padx=8, pady=(6, 0))

        def _btn(text: str, cmd: Callable[[], None]) -> tk.Button:
            b = tk.Button(
                toolbar, text=text, bg=t.card, fg=t.text,
                activebackground=t.btn_hover, font=t.font_small,
                relief="flat", padx=8, pady=2, cursor="hand2", command=cmd,
            )
            b.pack(side="left", padx=(0, 6))
            return b

        _btn("Fit All", self._fit)
        _btn("Open in Google Maps", self.open_in_google_maps)
        self._tile_btn = _btn("Tiles: OSM", self._toggle_tiles)

        self._map = tkintermapview.TkinterMapView(
            self.frame, height=240, corner_radius=0
        )
        self._map.pack(fill="both", expand=True, padx=8, pady=8)
        self._map.set_position(*self.FINLAND_CENTER)
        self._map.set_zoom(5)

        # A hidden notebook tab has no real size, so fitting must wait
        # until the panel is actually shown.
        self.frame.bind("<Map>", lambda _e: self._fit_if_needed())

    # ------------------------------------------------------------------
    # Public API (same as MapPanel)
    # ------------------------------------------------------------------

    def update(self, records: list[Record], columns: tuple[str, ...]) -> None:
        self._records = records
        self._selected = None
        if "latitude" in columns and "longitude" in columns:
            self._mode = "point"
        elif all(c in columns for c in (
            "start_latitude", "start_longitude", "end_latitude", "end_longitude"
        )):
            self._mode = "trip"
        else:
            self._mode = None
        self._redraw()

    def clear(self) -> None:
        self._records = []
        self._mode = None
        self._selected = None
        self._redraw()

    def highlight_record(self, record: Record | None) -> None:
        self._selected = record
        if self._map is None:
            return
        for m in self._hl_markers:
            try:
                m.delete()
            except Exception:  # noqa: BLE001
                pass
        self._hl_markers = []
        if record is None or self._mode is None:
            return

        pts = self._record_points(record)
        t = self.theme
        for lat, lon in pts:
            self._hl_markers.append(self._map.set_marker(
                lat, lon, text=f"{lat:.5f}, {lon:.5f}",
                marker_color_circle=t.orange, marker_color_outside=t.red,
            ))
        if len(pts) == 1:
            self._map.set_position(*pts[0])
            self._map.set_zoom(12)
        else:
            self._fit_points(pts)

    def open_in_google_maps(self) -> None:
        """Open the selected record (or the first one) in Google Maps."""
        rec = self._selected or (self._records[0] if self._records else None)
        if rec is None or self._mode is None:
            return
        pts = self._record_points(rec)
        if self._mode == "trip":
            (a, b), (c, d) = pts
            url = f"https://www.google.com/maps/dir/{a},{b}/{c},{d}"
        else:
            lat, lon = pts[0]
            url = f"https://www.google.com/maps/search/?api=1&query={lat},{lon}"
        webbrowser.open(url)

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    def _record_points(self, rec: Record) -> list[tuple[float, float]]:
        if self._mode == "point":
            return [(rec["latitude"], rec["longitude"])]
        if self._mode == "trip":
            return [
                (rec["start_latitude"], rec["start_longitude"]),
                (rec["end_latitude"], rec["end_longitude"]),
            ]
        return []

    def _redraw(self) -> None:
        if self._map is None:
            return
        self._map.delete_all_marker()
        self._map.delete_all_path()
        self._hl_markers = []
        if not self._records or self._mode is None:
            return

        t = self.theme
        step = max(1, len(self._records) // self.MAX_DRAWN)
        for rec in self._records[::step]:
            pts = self._record_points(rec)
            if self._mode == "point":
                lat, lon = pts[0]
                self._map.set_marker(
                    lat, lon,
                    marker_color_circle=t.accent_secondary,
                    marker_color_outside=t.accent,
                    command=self._make_click(lat, lon),
                )
            else:
                self._map.set_path(pts, color=t.accent, width=2)
                self._map.set_marker(
                    *pts[0], marker_color_circle=t.accent_secondary,
                    marker_color_outside=t.accent,
                    command=self._make_click(*pts[0]),
                )
                self._map.set_marker(
                    *pts[1], marker_color_circle=t.purple,
                    marker_color_outside=t.purple,
                    command=self._make_click(*pts[1]),
                )

        self._needs_fit = True
        self._fit_if_needed()

    def _make_click(self, lat: float, lon: float) -> Callable[[Any], None]:
        def handler(_marker: Any) -> None:
            if self._on_point_click is not None:
                self._on_point_click(f"{lat:.5f}, {lon:.5f}")
        return handler

    def _fit_if_needed(self) -> None:
        if self._needs_fit and self.frame.winfo_ismapped():
            self._needs_fit = False
            self.frame.after_idle(self._fit)

    def _fit(self) -> None:
        pts = [p for rec in self._records for p in self._record_points(rec)]
        if pts and self._map is not None:
            self._fit_points(pts)

    def _fit_points(self, pts: list[tuple[float, float]]) -> None:
        if self._map is None or not pts:
            return
        lats = [p[0] for p in pts]
        lons = [p[1] for p in pts]
        lat_min, lat_max = min(lats), max(lats)
        lon_min, lon_max = min(lons), max(lons)
        if lat_max - lat_min < 0.01 and lon_max - lon_min < 0.01:
            self._map.set_position((lat_min + lat_max) / 2, (lon_min + lon_max) / 2)
            self._map.set_zoom(13)
            return
        pad_lat = (lat_max - lat_min) * 0.08
        pad_lon = (lon_max - lon_min) * 0.08
        self._map.fit_bounding_box(
            (min(lat_max + pad_lat, 85.0), lon_min - pad_lon),
            (max(lat_min - pad_lat, -85.0), lon_max + pad_lon),
        )

    def _toggle_tiles(self) -> None:
        """Switch between OpenStreetMap and Google tiles.

        Note: Google's terms of service do not officially allow using their
        tile URLs outside the official Maps APIs. Fine for a quick demo; for
        anything public, use OSM or the official Maps JavaScript API.
        """
        if self._map is None:
            return
        self._using_google = not self._using_google
        if self._using_google:
            self._map.set_tile_server(_GOOGLE_TILES, max_zoom=22)
            self._tile_btn.configure(text="Tiles: Google")
        else:
            self._map.set_tile_server(_OSM_TILES, max_zoom=19)
            self._tile_btn.configure(text="Tiles: OSM")


class MapHub:
    """Forwards update / clear / highlight_record to several map panels."""

    def __init__(self, *panels: Any) -> None:
        self.panels = panels

    def update(self, records: list[Record], columns: tuple[str, ...]) -> None:
        for p in self.panels:
            p.update(records, columns)

    def clear(self) -> None:
        for p in self.panels:
            p.clear()

    def highlight_record(self, record: Record | None) -> None:
        for p in self.panels:
            p.highlight_record(record)
