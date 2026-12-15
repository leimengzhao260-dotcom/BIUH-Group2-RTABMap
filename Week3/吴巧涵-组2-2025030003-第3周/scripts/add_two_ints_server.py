#!/usr/bin/env python3
"""ROS 1 service server for the Week 3 AddTwoInts service."""

import rospy
from beginner_tutorials.srv import AddTwoInts, AddTwoIntsResponse


def handle_add_two_ints(request):
    total = request.a + request.b
    rospy.loginfo("Received request: %d + %d", request.a, request.b)
    rospy.loginfo("Computed response: %d", total)
    return AddTwoIntsResponse(total)


def main():
    rospy.init_node("add_two_ints_server")
    rospy.Service("/add_two_ints", AddTwoInts, handle_add_two_ints)
    rospy.loginfo(
        "Service /add_two_ints is ready (type: beginner_tutorials/AddTwoInts)."
    )
    rospy.spin()


if __name__ == "__main__":
    main()
