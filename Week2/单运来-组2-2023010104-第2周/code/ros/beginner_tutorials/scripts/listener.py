#!/usr/bin/env python3
import rospy
from std_msgs.msg import String


def receive(message):
    rospy.loginfo("I heard: [%s]", message.data)


if __name__ == "__main__":
    rospy.init_node("listener", anonymous=True)
    rospy.Subscriber("chatter", String, receive)
    rospy.spin()
