#!/usr/bin/env python3
# listener.py：订阅者，收到 /chatter 的消息后打印出来
import rospy
from std_msgs.msg import String


def callback(data):
    rospy.loginfo("I heard: [%s]", data.data)


def listener():
    rospy.init_node('listener', anonymous=True)
    rospy.Subscriber('chatter', String, callback)
    rospy.spin()


if __name__ == '__main__':
    listener()
