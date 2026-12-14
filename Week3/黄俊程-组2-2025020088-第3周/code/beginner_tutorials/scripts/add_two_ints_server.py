#!/usr/bin/env python3
# add_two_ints_server.py：两整数求和服务端
# 注册 /add_two_ints 服务，收到请求后计算 a + b，把结果作为响应返回
import rospy
from beginner_tutorials.srv import AddTwoInts, AddTwoIntsResponse


def handle_add_two_ints(req):
    """服务回调：req 是请求（a、b），返回值是响应（sum）。"""
    rospy.loginfo("收到请求: a=%d, b=%d", req.a, req.b)
    total = req.a + req.b
    rospy.loginfo("计算完成，返回响应: sum=%d", total)
    return AddTwoIntsResponse(total)


def add_two_ints_server():
    rospy.init_node('add_two_ints_server')
    # 服务名 add_two_ints，服务类型 AddTwoInts，回调 handle_add_two_ints
    rospy.Service('add_two_ints', AddTwoInts, handle_add_two_ints)
    rospy.loginfo("服务 /add_two_ints 已就绪，等待客户端请求 ...")
    # spin 让节点停在这里，继续处理后续请求
    rospy.spin()


if __name__ == '__main__':
    add_two_ints_server()
