#!/usr/bin/env python3
"""Convert the Turtlesim 2D pose into an odom -> base_link TF."""

from math import cos, sin

import rospy
import tf2_ros
from geometry_msgs.msg import TransformStamped
from turtlesim.msg import Pose


class PoseToTf(object):
    def __init__(self):
        self.origin_x = None
        self.origin_y = None
        self.broadcaster = tf2_ros.TransformBroadcaster()
        self.subscriber = rospy.Subscriber(
            "/turtle1/pose", Pose, self.pose_callback, queue_size=10
        )
        rospy.loginfo(
            "Waiting for /turtle1/pose; odom -> base_link TF will be published."
        )

    def pose_callback(self, pose):
        if self.origin_x is None:
            self.origin_x = pose.x
            self.origin_y = pose.y
            rospy.loginfo(
                "First pose: x=%.3f, y=%.3f, theta=%.3f; using its X/Y as the odom origin.",
                pose.x,
                pose.y,
                pose.theta,
            )

        transform = TransformStamped()
        transform.header.stamp = rospy.Time.now()
        transform.header.frame_id = "odom"
        transform.child_frame_id = "base_link"
        transform.transform.translation.x = pose.x - self.origin_x
        transform.transform.translation.y = pose.y - self.origin_y
        transform.transform.translation.z = 0.0
        transform.transform.rotation.x = 0.0
        transform.transform.rotation.y = 0.0
        transform.transform.rotation.z = sin(pose.theta / 2.0)
        transform.transform.rotation.w = cos(pose.theta / 2.0)
        self.broadcaster.sendTransform(transform)


def main():
    rospy.init_node("pose_to_tf")
    PoseToTf()
    rospy.spin()


if __name__ == "__main__":
    main()
