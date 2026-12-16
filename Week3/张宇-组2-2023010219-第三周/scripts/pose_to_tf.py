#!/usr/bin/env python3
import math
import rospy
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster
from turtlesim.msg import Pose


class PoseToTf:
    def __init__(self):
        self.origin_x = None
        self.origin_y = None
        self.broadcaster = TransformBroadcaster()
        rospy.Subscriber("/turtle1/pose", Pose, self.pose_callback)
        rospy.loginfo("pose_to_tf started, waiting for /turtle1/pose ...")

    def pose_callback(self, msg):
        # 以第一帧的 X、Y 作为平移原点
        if self.origin_x is None:
            self.origin_x = msg.x
            self.origin_y = msg.y
            rospy.loginfo(
                "origin set: x=%.3f y=%.3f", self.origin_x, self.origin_y
            )

        t = TransformStamped()
        t.header.stamp = rospy.Time.now()
        t.header.frame_id = "odom"
        t.child_frame_id = "base_link"

        # 位置：相对第一帧原点的偏移
        t.transform.translation.x = msg.x - self.origin_x
        t.transform.translation.y = msg.y - self.origin_y
        t.transform.translation.z = 0.0

        # 姿态：平面偏航角 theta -> 四元数
        t.transform.rotation.x = 0.0
        t.transform.rotation.y = 0.0
        t.transform.rotation.z = math.sin(msg.theta / 2.0)
        t.transform.rotation.w = math.cos(msg.theta / 2.0)

        self.broadcaster.sendTransform(t)


if __name__ == "__main__":
    rospy.init_node("pose_to_tf")
    PoseToTf()
    rospy.spin()