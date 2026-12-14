#!/usr/bin/env python3
# static_sensor_tf.py：用 tf2_ros 的 StaticTransformBroadcaster 发布传感器的三维安装关系
#
#   base_link ──┬── laser                x=+0.12 m  z=+0.18 m，方向与车体一致
#               ├── imu_link             x= 0.00 m  z=+0.08 m，方向与车体一致
#               └── camera_link          x=+0.20 m  z=+0.30 m，方向与车体一致
#                        └── camera_optical_frame   按 REP 103：z 向前、x 向右、y 向下
#
import math

import rospy
import tf2_ros
import geometry_msgs.msg


def make_transform(parent, child, xyz, rpy):
    t = geometry_msgs.msg.TransformStamped()
    t.header.stamp = rospy.Time.now()
    t.header.frame_id = parent
    t.child_frame_id = child
    t.transform.translation.x = xyz[0]
    t.transform.translation.y = xyz[1]
    t.transform.translation.z = xyz[2]
    # 由 roll/pitch/yaw 换算四元数（这里只用到绕单轴的 90° 旋转）
    from tf.transformations import quaternion_from_euler
    q = quaternion_from_euler(rpy[0], rpy[1], rpy[2])
    t.transform.rotation.x = q[0]
    t.transform.rotation.y = q[1]
    t.transform.rotation.z = q[2]
    t.transform.rotation.w = q[3]
    return t


def main():
    rospy.init_node('static_sensor_tf')
    broadcaster = tf2_ros.StaticTransformBroadcaster()

    # 相机安装方向与车体一致，沿 X 前移 0.20 m、沿 Z 上移 0.30 m
    camera_rpy = (0.0, 0.0, 0.0)
    # 光学坐标系：绕 Z 轴 -90°，再绕 X 轴 -90°
    #   x_opt = -y_cam（向右）  y_opt = -z_cam（向下）  z_opt = +x_cam（向前）
    optical_rpy = (-math.pi / 2.0, 0.0, -math.pi / 2.0)

    transforms = [
        make_transform('base_link', 'laser', (0.12, 0.0, 0.18), (0.0, 0.0, 0.0)),
        make_transform('base_link', 'imu_link', (0.0, 0.0, 0.08), (0.0, 0.0, 0.0)),
        make_transform('base_link', 'camera_link', (0.20, 0.0, 0.30), camera_rpy),
        make_transform('camera_link', 'camera_optical_frame',
                       (0.0, 0.0, 0.0), optical_rpy),
    ]

    broadcaster.sendTransform(transforms)
    rospy.loginfo("已发布 4 个静态 TF 到 /tf_static:")
    for t in transforms:
        rospy.loginfo("%s -> %s", t.header.frame_id, t.child_frame_id)
    # 静态 TF 走 /tf_static 话题（latched），但节点要活着，话题才一直在
    rospy.spin()


if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
