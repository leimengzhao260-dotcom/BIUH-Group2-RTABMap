#!/usr/bin/env python3
import rospy
import tf2_ros
import geometry_msgs.msg
from turtlesim.msg import Pose
import math
import tf.transformations as tft

class TurtleTFBroadcaster:
    def __init__(self):
        rospy.init_node('turtle_tf_broadcaster')
        self.tf_broadcaster = tf2_ros.TransformBroadcaster()
        
        # 记录第一帧的坐标作为原点
        self.origin_x = None
        self.origin_y = None
        
        rospy.Subscriber('/turtle1/pose', Pose, self.pose_callback)

    def pose_callback(self, msg):
        if self.origin_x is None:
            self.origin_x = msg.x
            self.origin_y = msg.y

        t = geometry_msgs.msg.TransformStamped()
        t.header.stamp = rospy.Time.now()
        t.header.frame_id = "odom"
        t.child_frame_id = "base_link"
        
        # 平移：当前坐标减去第一帧坐标
        t.transform.translation.x = msg.x - self.origin_x
        t.transform.translation.y = msg.y - self.origin_y
        t.transform.translation.z = 0.0
        
        # 旋转：Turtlesim 只有偏航角(yaw)
        # 将偏航角转为四元数
        q = tft.quaternion_from_euler(0, 0, msg.theta)
        t.transform.rotation.x = q[0]
        t.transform.rotation.y = q[1]
        t.transform.rotation.z = q[2]
        t.transform.rotation.w = q[3]

        self.tf_broadcaster.sendTransform(t)

if __name__ == '__main__':
    try:
        TurtleTFBroadcaster()
        rospy.spin()
    except rospy.ROSInterruptException:
        pass
