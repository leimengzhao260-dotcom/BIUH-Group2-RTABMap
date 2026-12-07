#!/usr/bin/env python3
"""Open the standard ROS rqt tools with readable evidence window sizes."""

import runpy
import sys

from python_qt_binding.QtCore import QTimer


def prepare(plugin, graph=False):
    original = plugin.__init__

    def initialize(self, context):
        original(self, context)

        def configure():
            self._widget.window().resize(1000, 620)
            if graph:
                self._widget.graph_type_combo_box.setCurrentIndex(1)
                self._update_rosgraph()
                self.evidence_refresh = QTimer(self._widget)
                self.evidence_refresh.timeout.connect(self._update_rosgraph)
                self.evidence_refresh.start(1000)
            else:
                self._widget.autoscroll_checkbox.setChecked(False)
                self._data_plot.autoscroll(False)
                self._data_plot.set_xlim([0.0, 20.0])

        QTimer.singleShot(500, configure)

    plugin.__init__ = initialize


tool = sys.argv.pop(1)
if tool == "rqt_graph":
    from rqt_graph.ros_graph import RosGraph
    prepare(RosGraph, graph=True)
elif tool == "rqt_plot":
    from rqt_plot.plot import Plot
    prepare(Plot)
else:
    raise SystemExit("Expected rqt_graph or rqt_plot")

runpy.run_path(f"/opt/ros/noetic/lib/{tool}/{tool}", run_name="__main__")
