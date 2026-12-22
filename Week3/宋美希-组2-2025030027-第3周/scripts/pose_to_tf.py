#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务2 车体动态 TF：订阅 /turtle1/pose，发布 odom -> base_link。

- 第一帧的 X、Y 记为平移原点 (x0, y0)；
- 之后每帧平移取 (x - x0, y - y0, 0)，旋转取乌龟当前偏航角 theta（绕 Z 轴）；
- 时间戳取当前 ROS 时间 rospy.Time.now()。
"""
import math
import rospy
import tf2_ros
from geometry_msgs.msg import TransformStamped
from turtlesim.msg import Pose


class PoseToTf:
    def __init__(self):
        self.x0 = None
        self.y0 = None
        self.broadcaster = tf2_ros.TransformBroadcaster()
        self.sub = rospy.Subscriber('/turtle1/pose', Pose, self.pose_callback)
        rospy.loginfo("pose_to_tf 已启动：订阅 /turtle1/pose，等待第一帧作为原点...")

    def pose_callback(self, pose):
        if self.x0 is None:
            self.x0 = pose.x
            self.y0 = pose.y
            rospy.loginfo("原点已记录: x0=%.4f, y0=%.4f", self.x0, self.y0)

        t = TransformStamped()
        t.header.stamp = rospy.Time.now()
        t.header.frame_id = 'odom'
        t.child_frame_id = 'base_link'
        t.transform.translation.x = pose.x - self.x0
        t.transform.translation.y = pose.y - self.y0
        t.transform.translation.z = 0.0
        half = pose.theta / 2.0
        t.transform.rotation.x = 0.0
        t.transform.rotation.y = 0.0
        t.transform.rotation.z = math.sin(half)
        t.transform.rotation.w = math.cos(half)
        self.broadcaster.sendTransform(t)


if __name__ == '__main__':
    rospy.init_node('pose_to_tf')
    PoseToTf()
    rospy.spin()
