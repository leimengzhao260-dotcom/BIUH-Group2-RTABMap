#!/usr/bin/env python3
import rospy
from geometry_msgs.msg import Twist


def draw_circle():
    rospy.init_node('draw_circle', anonymous=True)
    pub = rospy.Publisher('/turtle1/cmd_vel', Twist, queue_size=10)
    rate = rospy.Rate(10)  # 10 Hz
    vel = Twist()
    vel.linear.x = 1.0   # 线速度 1.0 m/s
    vel.angular.z = 1.0  # 角速度 1.0 rad/s -> 半径 1.0 的圆
    rospy.loginfo("draw_circle: linear.x=%.1f angular.z=%.1f", vel.linear.x, vel.angular.z)
    while not rospy.is_shutdown():
        pub.publish(vel)
        rate.sleep()


if __name__ == '__main__':
    try:
        draw_circle()
    except rospy.ROSInterruptException:
        pass
