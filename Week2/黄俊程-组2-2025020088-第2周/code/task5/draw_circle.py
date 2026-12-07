#!/usr/bin/env python3
# draw_circle.py：让 turtlesim 一边前进一边转向，画出圆形轨迹
import rospy
from geometry_msgs.msg import Twist


def draw_circle():
    rospy.init_node('draw_circle', anonymous=True)
    pub = rospy.Publisher('/turtle1/cmd_vel', Twist, queue_size=10)
    rate = rospy.Rate(10)  # 10 Hz
    vel = Twist()
    vel.linear.x = 2.0    # 前进速度 v
    vel.angular.z = 1.0   # 转向角速度 w，圆半径 r = v / w = 2.0
    while not rospy.is_shutdown():
        pub.publish(vel)
        rate.sleep()


if __name__ == '__main__':
    try:
        draw_circle()
    except rospy.ROSInterruptException:
        pass
