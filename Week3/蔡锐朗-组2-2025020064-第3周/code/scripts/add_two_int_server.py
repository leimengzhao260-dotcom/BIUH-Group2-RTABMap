#!/usr/bin/env python3
import rospy
from beginner_tutorials.srv import AddTwoInts, AddTwoIntsResponse


def handle_add_two_int(req):
    resp = AddTwoIntsResponse()
    resp.sum = req.a + req.b
    rospy.loginfo("Request: a=%d, b=%d -> sum=%d", req.a, req.b, resp.sum)
    return resp


def add_two_int_server():
    rospy.init_node("add_two_int_server")
    rospy.Service("add_two_int", AddTwoInts, handle_add_two_int)
    rospy.loginfo("Ready to add two ints.")
    rospy.spin()


if __name__ == "__main__":
    add_two_int_server()
