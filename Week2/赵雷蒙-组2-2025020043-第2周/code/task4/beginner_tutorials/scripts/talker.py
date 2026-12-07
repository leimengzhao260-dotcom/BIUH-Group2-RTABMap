#!/usr/bin/env python3
import rospy
from std_msgs.msg import String

if __name__ == "__main__":
    rospy.init_node("talker")
    publisher = rospy.Publisher("/chatter", String, queue_size=10)
    rate = rospy.Rate(2)
    while not rospy.is_shutdown():
        message = "hello world"
        publisher.publish(String(data=message))
        rospy.loginfo("%s", message)
        rate.sleep()
