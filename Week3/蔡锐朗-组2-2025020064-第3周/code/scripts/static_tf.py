#!/usr/bin/env python3
import rospy
import tf2_ros
import geometry_msgs.msg


def make_transform(parent, child, x, y, z, q):
    t = geometry_msgs.msg.TransformStamped()
    t.header.stamp = rospy.Time.now()
    t.header.frame_id = parent
    t.child_frame_id = child
    t.transform.translation.x = x
    t.transform.translation.y = y
    t.transform.translation.z = z
    t.transform.rotation.x = q[0]
    t.transform.rotation.y = q[1]
    t.transform.rotation.z = q[2]
    t.transform.rotation.w = q[3]
    return t


def publish_static_tf():
    rospy.init_node("static_tf_broadcaster")
    static_broadcaster = tf2_ros.StaticTransformBroadcaster()

    transforms = []
    # 雷达：车体前上方
    transforms.append(make_transform("base_link", "laser", 0.15, 0.0, 0.25, (0, 0, 0, 1)))
    # IMU：车体中心上方
    transforms.append(make_transform("base_link", "imu_link", 0.0, 0.0, 0.10, (0, 0, 0, 1)))
    # 相机：沿 X 前移 0.20 m，沿 Z 上移 0.30 m，朝向与车体一致
    transforms.append(make_transform("base_link", "camera_link", 0.20, 0.0, 0.30, (0, 0, 0, 1)))
    # 相机光学坐标系：按 REP 103，仅旋转（rpy = -90, 0, -90）
    transforms.append(
        make_transform("camera_link", "camera_optical_frame", 0.0, 0.0, 0.0, (-0.5, 0.5, -0.5, 0.5))
    )

    static_broadcaster.sendTransform(transforms)
    rospy.loginfo("Static TF published: laser, imu_link, camera_link, camera_optical_frame")
    rospy.spin()


if __name__ == "__main__":
    publish_static_tf()
