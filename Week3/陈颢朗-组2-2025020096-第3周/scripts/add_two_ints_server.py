#!/usr/bin/env python3
import rospy
from beginner_tutorials.srv import AddTwoInts, AddTwoIntsResponse


def add(request):
    total = request.a + request.b
    if not -(2**63) <= total < 2**63:
        raise rospy.ServiceException("sum outside int64 range")
    rospy.loginfo("%d + %d = %d", request.a, request.b, total)
    return AddTwoIntsResponse(sum=total)


if __name__ == "__main__":
    rospy.init_node("add_two_ints_server")
    service = rospy.Service("/add_two_ints", AddTwoInts, add)
    rospy.loginfo("Ready: /add_two_ints")
    rospy.spin()
