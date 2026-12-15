#!/usr/bin/env python3

import sys
import rospy
from beginner_tutorials.srv import AddTwoInts

def add_two_ints_client(a, b):
    rospy.wait_for_service('/add_two_ints')
    try:
        add_two_ints = rospy.ServiceProxy('/add_two_ints', AddTwoInts)
        response = add_two_ints(a, b)
        return response.sum
    except rospy.ServiceException as e:
        print("Service call failed: %s" % e)

if __name__ == '__main__':
    if len(sys.argv) != 3:
        print("usage: add_two_ints_client.py A B")
        sys.exit(1)

    rospy.init_node('add_two_ints_client')
    a = int(sys.argv[1])
    b = int(sys.argv[2])
    print("sum = %d" % add_two_ints_client(a, b))
