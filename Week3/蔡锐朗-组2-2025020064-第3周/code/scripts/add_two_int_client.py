#!/usr/bin/env python3
import sys
import rospy
from beginner_tutorials.srv import AddTwoInts


def add_two_int_client(a, b):
    rospy.wait_for_service("add_two_int")
    try:
        add_two_int = rospy.ServiceProxy("add_two_int", AddTwoInts)
        resp = add_two_int(a, b)
        rospy.loginfo("Sum: %d", resp.sum)
    except rospy.ServiceException as e:
        rospy.logerr("Service call failed: %s", e)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: add_two_int_client.py <a> <b>")
        sys.exit(1)
    rospy.init_node("add_two_int_client")
    add_two_int_client(int(sys.argv[1]), int(sys.argv[2]))
