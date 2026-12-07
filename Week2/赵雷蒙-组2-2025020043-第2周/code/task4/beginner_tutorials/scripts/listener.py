#!/usr/bin/env python3
import rospy
from std_msgs.msg import String

def on_message(message):
    rospy.loginfo("I heard: [%s]", message.data)

if __name__ == "__main__":
    # Set anonymous=False (or omit the argument) for the same-name comparison.
    rospy.init_node("listener", anonymous=True)
    rospy.Subscriber("/chatter", String, on_message)
    rospy.spin()
