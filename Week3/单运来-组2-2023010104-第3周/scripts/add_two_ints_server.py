#!/usr/bin/env python3
import rospy
from beginner_tutorials.srv import AddTwoInts, AddTwoIntsResponse


def add(request):
    result = request.a + request.b
    if not -(1 << 63) <= result < (1 << 63):
        raise rospy.ServiceException("sum exceeds int64")
    rospy.loginfo("%d + %d = %d", request.a, request.b, result)
    return AddTwoIntsResponse(result)


if __name__ == "__main__":
    rospy.init_node("add_two_ints_server")
    service = rospy.Service("/add_two_ints", AddTwoInts, add)
    rospy.loginfo("Ready: %s", service.resolved_name)
    rospy.spin()
