#!/usr/bin/env python3

import rospy
from std_msgs.msg import String

rospy.init_node("talker", anonymous=True)

pub = rospy.Publisher("chatter", String, queue_size=10)

rate = rospy.Rate(10)

while not rospy.is_shutdown():
    message = "hello world"
    rospy.loginfo(message)
    pub.publish(message)
    rate.sleep()