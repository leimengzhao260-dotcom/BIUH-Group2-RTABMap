#!/usr/bin/env python3
"""ROS 1 client for the Week 3 AddTwoInts service."""

import sys

import rospy
from beginner_tutorials.srv import AddTwoInts


def main():
    if len(sys.argv) != 3:
        print("Usage: rosrun beginner_tutorials add_two_ints_client.py <a> <b>")
        sys.exit(1)

    try:
        a = int(sys.argv[1])
        b = int(sys.argv[2])
    except ValueError:
        print("Both arguments must be integers.")
        sys.exit(1)

    rospy.init_node("add_two_ints_client")
    rospy.loginfo("Waiting for /add_two_ints service...")
    rospy.wait_for_service("/add_two_ints")
    rospy.loginfo("/add_two_ints service is available.")

    try:
        add_two_ints = rospy.ServiceProxy("/add_two_ints", AddTwoInts)
        response = add_two_ints(a, b)
        print("Request: {} + {}".format(a, b))
        print("Response: {}".format(response.sum))
        print("{} + {} = {}".format(a, b, response.sum))
    except rospy.ServiceException as exc:
        rospy.logerr("Service call failed: %s", exc)
        sys.exit(1)


if __name__ == "__main__":
    main()
