#!/usr/bin/env python3
# pose_to_tf.py：订阅 /turtle1/pose，把乌龟的平面位姿发布成 odom -> base_link 的动态 TF
# 第一帧的 X、Y 作为平移原点，偏航角取乌龟朝向 theta，时间戳用当前 ROS 时间
import rospy
import tf2_ros
import geometry_msgs.msg
from tf.transformations import quaternion_from_euler
from turtlesim.msg import Pose


class PoseToTF(object):
    def __init__(self):
        rospy.init_node('pose_to_tf')
        self.broadcaster = tf2_ros.TransformBroadcaster()
        self.origin = None          # (x0, y0)，第一帧的坐标
        self.count = 0
        self.tf_msg = geometry_msgs.msg.TransformStamped()
        self.tf_msg.header.frame_id = 'odom'        # 父坐标系
        self.tf_msg.child_frame_id = 'base_link'    # 子坐标系
        rospy.Subscriber('/turtle1/pose', Pose, self.pose_callback)
        rospy.loginfo("pose_to_tf 已启动：odom -> base_link")

    def pose_callback(self, msg):
        # 第一帧记下来当原点，之后所有位姿都相对它
        if self.origin is None:
            self.origin = (msg.x, msg.y)
            rospy.loginfo("记录平移原点: x0=%.3f, y0=%.3f", msg.x, msg.y)

        x = msg.x - self.origin[0]
        y = msg.y - self.origin[1]
        # 平面运动只有绕 Z 轴的偏航角，roll、pitch 置 0
        q = quaternion_from_euler(0.0, 0.0, msg.theta)

        self.tf_msg.header.stamp = rospy.Time.now()   # 当前 ROS 时间戳
        self.tf_msg.transform.translation.x = x
        self.tf_msg.transform.translation.y = y
        self.tf_msg.transform.translation.z = 0.0
        self.tf_msg.transform.rotation.x = q[0]
        self.tf_msg.transform.rotation.y = q[1]
        self.tf_msg.transform.rotation.z = q[2]
        self.tf_msg.transform.rotation.w = q[3]
        self.broadcaster.sendTransform(self.tf_msg)

        self.count += 1
        if self.count % 300 == 0:
            rospy.loginfo("base x=%.2f y=%.2f yaw=%.0f",
                          x, y, msg.theta * 180.0 / 3.1415926)


if __name__ == '__main__':
    try:
        PoseToTF()
        rospy.spin()
    except rospy.ROSInterruptException:
        pass
