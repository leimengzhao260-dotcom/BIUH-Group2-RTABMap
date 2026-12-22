#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务1 服务端：注册 /add_two_ints 服务，收到请求后计算 a + b 并返回 sum。"""
import rospy
from beginner_tutorials.srv import AddTwoInts, AddTwoIntsResponse


def handle_add_two_ints(req):
    result = req.a + req.b
    rospy.loginfo("收到请求: a=%d, b=%d -> 计算 sum=%d 并返回", req.a, req.b, result)
    return AddTwoIntsResponse(result)


def add_two_ints_server():
    rospy.init_node('add_two_ints_server')
    rospy.Service('add_two_ints', AddTwoInts, handle_add_two_ints)
    rospy.loginfo("服务 /add_two_ints 已注册（类型 beginner_tutorials/AddTwoInts），等待请求...")
    rospy.spin()


if __name__ == '__main__':
    add_two_ints_server()
