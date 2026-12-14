#!/usr/bin/env python3
import rospy
from beginner_tutorials.srv import AddTwoInts, AddTwoIntsResponse

def add(request):
    total = request.a + request.b
    rospy.loginfo("%s + %s = %s", request.a, request.b, total)
    return AddTwoIntsResponse(sum=total)

if __name__ == "__main__":
    rospy.init_node("add_two_ints_server")
    rospy.Service("/add_two_ints", AddTwoInts, add)
    rospy.loginfo("Ready: /add_two_ints")
    rospy.spin()
