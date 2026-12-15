#!/usr/bin/env python3
"""Publish the Week 3 static sensor mounting transforms using tf2_ros."""

import rospy
import tf2_ros
from geometry_msgs.msg import TransformStamped


def make_transform(parent, child, translation, rotation=(0.0, 0.0, 0.0, 1.0)):
    transform = TransformStamped()
    transform.header.stamp = rospy.Time.now()
    transform.header.frame_id = parent
    transform.child_frame_id = child
    transform.transform.translation.x, transform.transform.translation.y, transform.transform.translation.z = translation
    transform.transform.rotation.x, transform.transform.rotation.y, transform.transform.rotation.z, transform.transform.rotation.w = rotation
    return transform


def main():
    rospy.init_node("static_sensor_tf")
    broadcaster = tf2_ros.StaticTransformBroadcaster()

    transforms = [
        make_transform("base_link", "laser", (0.18, 0.0, 0.22)),
        make_transform("base_link", "imu_link", (0.0, 0.0, 0.10)),
        make_transform("base_link", "camera_link", (0.20, 0.0, 0.30)),
        make_transform(
            "camera_link",
            "camera_optical_frame",
            (0.0, 0.0, 0.0),
            (-0.5, 0.5, -0.5, 0.5),
        ),
    ]
    broadcaster.sendTransform(transforms)
    rospy.loginfo(
        "Published static TF: base_link->laser (0.18, 0, 0.22), "
        "base_link->imu_link (0, 0, 0.10), "
        "base_link->camera_link (0.20, 0, 0.30), "
        "camera_link->camera_optical_frame with quaternion (-0.5, 0.5, -0.5, 0.5)."
    )
    rospy.spin()


if __name__ == "__main__":
    main()
