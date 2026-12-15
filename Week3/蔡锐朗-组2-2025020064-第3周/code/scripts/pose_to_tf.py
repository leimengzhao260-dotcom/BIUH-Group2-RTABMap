#!/usr/bin/env python3
import rospy
import tf2_ros
from geometry_msgs.msg import TransformStamped
from tf.transformations import quaternion_from_euler
from turtlesim.msg import Pose

first = True
origin_x = 0.0
origin_y = 0.0
broadcaster = None


def pose_callback(msg):
    global first, origin_x, origin_y

    if first:
        origin_x, origin_y = msg.x, msg.y   # 第一帧位姿作为平移原点
        first = False

    t = TransformStamped()
    t.header.stamp = rospy.Time.now()
    t.header.frame_id = "odom"
    t.child_frame_id = "base_link"
    t.transform.translation.x = msg.x - origin_x
    t.transform.translation.y = msg.y - origin_y
    t.transform.translation.z = 0.0

    q = quaternion_from_euler(0.0, 0.0, msg.theta)
    t.transform.rotation.x = q[0]
    t.transform.rotation.y = q[1]
    t.transform.rotation.z = q[2]
    t.transform.rotation.w = q[3]

    broadcaster.sendTransform(t)


def main():
    global broadcaster
    rospy.init_node("pose_to_tf")
    broadcaster = tf2_ros.TransformBroadcaster()
    rospy.Subscriber("/turtle1/pose", Pose, pose_callback)
    rospy.spin()


if __name__ == "__main__":
    main()
