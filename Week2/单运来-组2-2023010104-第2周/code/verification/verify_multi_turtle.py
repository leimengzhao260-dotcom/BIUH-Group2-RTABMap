#!/usr/bin/env python3
"""Run the two-turtle experiment with a private ROS master and capture evidence."""

import argparse
import contextlib
import math
import os
from pathlib import Path
import re
import shlex
import signal
import subprocess
import sys
import tempfile
import time

import gi
import rospy
from turtlesim.msg import Pose

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkX11", "3.0")
from gi.repository import Gtk, Gdk, GdkX11


def stop(process):
    for sig, delay in ((signal.SIGINT, 3), (signal.SIGTERM, 2), (signal.SIGKILL, 2)):
        try:
            os.killpg(process.pid, sig)
        except ProcessLookupError:
            return
        try:
            process.wait(timeout=delay)
            return
        except subprocess.TimeoutExpired:
            pass


def command(args):
    result = subprocess.run(args, check=True, text=True, stdout=subprocess.PIPE, timeout=6)
    print("$", shlex.join(args), flush=True)
    print(result.stdout.strip(), flush=True)
    return result.stdout


def screenshot(pid, path):
    for _ in range(10):
        root = subprocess.check_output(["xprop", "-root", "_NET_CLIENT_LIST"], text=True, timeout=3)
        for wid in re.findall(r"0x[0-9a-f]+", root):
            props = subprocess.run(
                ["xprop", "-id", wid, "_NET_WM_PID", "_NET_WM_NAME"], text=True,
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=3
            ).stdout
            if not re.search(rf"_NET_WM_PID.*= {pid}(?:\n|$)", props):
                continue
            window = GdkX11.X11Window.foreign_new_for_display(Gdk.Display.get_default(), int(wid, 16))
            if window and window.get_width() >= 460:
                pixels = Gdk.pixbuf_get_from_window(window, 0, 0, window.get_width(), window.get_height())
                if pixels:
                    pixels.savev(str(path), "png", [], [])
                    return
        time.sleep(0.25)
    raise RuntimeError(f"Could not capture window of process {pid}")


def capture_commands(text, path):
    window = Gtk.Window(title="Week2 多乌龟命令与实测结果")
    window.set_default_size(1120, 420)
    view = Gtk.TextView(editable=False, cursor_visible=False, monospace=True)
    view.set_left_margin(12)
    view.set_top_margin(10)
    view.get_buffer().set_text(text)
    window.add(view)
    window.show_all()
    for _ in range(12):
        while Gtk.events_pending():
            Gtk.main_iteration_do(False)
        time.sleep(0.05)
    gdk_window = window.get_window()
    pixels = Gdk.pixbuf_get_from_window(gdk_window, 0, 0, gdk_window.get_width(), gdk_window.get_height())
    pixels.savev(str(path), "png", [], [])
    window.destroy()


def pose(namespace):
    value = rospy.wait_for_message(f"/{namespace}/turtle1/pose", Pose, timeout=4)
    return (value.x, value.y, value.theta)


def publish_args(namespace, speed, turn=0.0):
    return [
        "rostopic", "pub", "-r", "5", f"/{namespace}/turtle1/cmd_vel",
        "geometry_msgs/Twist", f"{{linear: {{x: {speed}}}, angular: {{z: {turn}}}}}",
    ]


def run():
    task = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--launch", type=Path, default=task / "src" / "multi_turtle.launch")
    parser.add_argument("--results", type=Path, default=task / "results")
    parser.add_argument("--images", type=Path, default=task.parent / "screenshots")
    options = parser.parse_args()
    results, images = options.results, options.images
    results.mkdir(parents=True, exist_ok=True)
    images.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="week02-multi-") as runtime, contextlib.ExitStack() as stack:
        os.environ.update(ROS_HOME=runtime, ROS_MASTER_URI="http://127.0.0.1:11423",
                          ROS_IP="127.0.0.1", PYTHONUNBUFFERED="1", XDG_CONFIG_HOME=runtime)
        os.environ.pop("ROS_HOSTNAME", None)

        def start(name, args):
            print("$", shlex.join(args), flush=True)
            log = stack.enter_context((results / f"{name}.txt").open("w"))
            process = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT,
                                       start_new_session=True)
            stack.callback(stop, process)
            return process

        launch = start("launch", ["roslaunch", "-p", "11423", str(options.launch.resolve())])
        import rosgraph
        for _ in range(40):
            if launch.poll() is not None:
                raise RuntimeError("roslaunch stopped before both turtles became available")
            if rosgraph.is_master_online():
                break
            time.sleep(0.2)
        else:
            raise RuntimeError("Private ROS master did not start")

        rospy.init_node("week2_multi_check", disable_signals=True)
        topics = ("sim1", "sim2")
        for namespace in topics:
            pose(namespace)
        command(["rostopic", "list"])
        evidence = []
        for namespace, speed in zip(topics, (1.0, 0.7)):
            before = [pose(name) for name in topics]
            args = publish_args(namespace, speed)
            publisher = start(f"pub-{namespace}", args)
            time.sleep(2.7)
            stop(publisher)
            time.sleep(1.2)
            after = [pose(name) for name in topics]
            deltas = [math.dist(a[:2], b[:2]) for a, b in zip(before, after)]
            active = topics.index(namespace)
            assert deltas[active] > 0.5 and deltas[1 - active] < 0.001, deltas
            evidence.append("$ " + shlex.join(args))
            for name, initial, final, delta in zip(topics, before, after, deltas):
                evidence.append(f"{name}: {initial[:2]} -> {final[:2]}, displacement={delta:.4f}")
            print("\n".join(evidence[-3:]), flush=True)

        for namespace in topics:
            info = command(["rosnode", "info", f"/{namespace}/turtlesim"])
            pid = int(re.search(r"Pid:\s+(\d+)", info, re.I).group(1))
            screenshot(pid, images / f"06-{namespace}.png")
        capture_commands("\n\n".join(evidence), images / "06-control.png")

        rqt = [sys.executable, str(Path(__file__).with_name("rqt_views.py"))]
        plot = start("rqt-plot", [*rqt, "rqt_plot", "/sim1/turtle1/cmd_vel/linear/x"])
        graph = start("rqt-graph", [*rqt, "rqt_graph"])
        other = start("pub-graph-sim2", publish_args("sim2", 0.45, 0.65))
        time.sleep(2.5)
        for index, speed in enumerate((0.25, 0.85, 0.4)):
            publisher = start(f"pub-plot-{index}", publish_args("sim1", speed, 0.8))
            time.sleep(2.3)
            topic = "/sim1/turtle1/cmd_vel"
            if index == 0:
                command(["rostopic", "info", topic])
                command(["rostopic", "info", "/sim2/turtle1/cmd_vel"])
            reading = command(["rostopic", "echo", "-n", "1", f"{topic}/linear/x"])
            assert str(speed) in reading.splitlines(), reading
            if index == 2:
                screenshot(plot.pid, images / "06-rqt-plot.png")
                screenshot(graph.pid, images / "06-rqt-graph.png")
            stop(publisher)
        stop(other)
        rospy.signal_shutdown("Week2 experiment complete")
        print("Both independent controls and all three plotted command values verified.", flush=True)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    run()
