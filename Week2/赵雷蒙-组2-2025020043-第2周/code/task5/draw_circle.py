#!/usr/bin/env python3
import rospy
from geometry_msgs.msg import Twist

if __name__ == "__main__":
    rospy.init_node("draw_circle")
    publisher = rospy.Publisher("/turtle1/cmd_vel", Twist, queue_size=10)
    velocity = Twist()
    velocity.linear.x = 1.0
    velocity.angular.z = 1.0
    rate = rospy.Rate(10)
    while not rospy.is_shutdown():
        publisher.publish(velocity)
        rate.sleep()
