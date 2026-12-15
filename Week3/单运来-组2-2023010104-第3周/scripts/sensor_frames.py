#!/usr/bin/env python3
import rospy
import tf2_ros
from geometry_msgs.msg import TransformStamped
from math import pi
from tf.transformations import quaternion_from_euler


def transform(parent, child, xyz, rpy):
    message = TransformStamped()
    message.header.stamp = rospy.Time.now()
    message.header.frame_id = parent
    message.child_frame_id = child
    t, q = message.transform.translation, message.transform.rotation
    t.x, t.y, t.z = xyz
    q.x, q.y, q.z, q.w = quaternion_from_euler(*rpy)
    return message


if __name__ == "__main__":
    rospy.init_node("sensor_frames")
    broadcaster = tf2_ros.StaticTransformBroadcaster()
    broadcaster.sendTransform([
        transform("base_link", "laser", (.16, 0, .22), (0, 0, 0)),
        transform("base_link", "imu_link", (0, 0, .10), (0, 0, 0)),
        transform("base_link", "camera_link", (.20, 0, .30), (0, 0, 0)),
        transform("camera_link", "camera_optical_frame", (0, 0, 0), (-pi/2, 0, -pi/2)),
    ])
    rospy.spin()
