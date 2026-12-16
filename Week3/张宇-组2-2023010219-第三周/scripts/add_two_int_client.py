#!/usr/bin/env python3
import sys
import rospy
from beginner_tutorials.srv import AddTwoInts, AddTwoIntsRequest

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("usage: add_two_int_client.py A B")
        sys.exit(1)
    a, b = int(sys.argv[1]), int(sys.argv[2])

    rospy.init_node("add_two_int_client")
    rospy.wait_for_service("add_two_int")
    try:
        client = rospy.ServiceProxy("add_two_int", AddTwoInts)
        resp = client(AddTwoIntsRequest(a=a, b=b))
        print("sum =", resp.sum)
    except rospy.ServiceException as e:
        rospy.logerr("service call failed: %s", e)