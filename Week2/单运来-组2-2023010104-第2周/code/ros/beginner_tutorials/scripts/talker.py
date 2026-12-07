#!/usr/bin/env python3
import rospy
from std_msgs.msg import String

if __name__ == "__main__":
    publisher = rospy.Publisher("chatter", String, queue_size=10)
    rospy.init_node("talker")
    rate = rospy.Rate(10)
    while not rospy.is_shutdown():
        message = "hello world {:.3f}".format(rospy.get_time())
        rospy.loginfo(message)
        publisher.publish(String(data=message))
        rate.sleep()
