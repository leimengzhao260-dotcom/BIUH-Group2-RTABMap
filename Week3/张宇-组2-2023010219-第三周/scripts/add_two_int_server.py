#!/usr/bin/env python3
import rospy
from beginner_tutorials.srv import AddTwoInts, AddTwoIntsResponse

def handle(req):
    result = req.a + req.b
    rospy.loginfo("%d + %d = %d", req.a, req.b, result)
    return AddTwoIntsResponse(result)

if __name__ == "__main__":
    rospy.init_node("add_two_int_server")
    rospy.Service("add_two_int", AddTwoInts, handle)
    rospy.loginfo("service add_two_int ready")
    rospy.spin()