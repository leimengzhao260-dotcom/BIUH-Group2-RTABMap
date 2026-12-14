#!/usr/bin/env python3
from math import sin, cos
import rospy
import tf2_ros
from geometry_msgs.msg import TransformStamped
from turtlesim.msg import Pose

class PoseBridge:
    def __init__(self):
        self.origin = None
        self.broadcaster = tf2_ros.TransformBroadcaster()
        self.subscription = rospy.Subscriber("/turtle1/pose", Pose, self.on_pose, queue_size=5)

    def on_pose(self, pose):
        if self.origin is None:
            self.origin = (pose.x, pose.y)
        transform = TransformStamped()
        transform.header.stamp = rospy.Time.now()
        transform.header.frame_id = "odom"
        transform.child_frame_id = "base_link"
        transform.transform.translation.x = pose.x - self.origin[0]
        transform.transform.translation.y = pose.y - self.origin[1]
        transform.transform.rotation.z = sin(pose.theta / 2)
        transform.transform.rotation.w = cos(pose.theta / 2)
        self.broadcaster.sendTransform(transform)

if __name__ == "__main__":
    rospy.init_node("pose_to_tf")
    PoseBridge()
    rospy.spin()
