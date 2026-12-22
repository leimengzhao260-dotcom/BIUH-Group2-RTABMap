#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务1 客户端：从命令行接收两个整数，等待 /add_two_ints 服务可用后发送请求并显示结果。"""
import sys
import rospy
from beginner_tutorials.srv import AddTwoInts


def add_two_ints_client(a, b):
    rospy.loginfo("等待服务 /add_two_ints ...")
    rospy.wait_for_service('add_two_ints')
    try:
        add_two_ints = rospy.ServiceProxy('add_two_ints', AddTwoInts)
        resp = add_two_ints(a, b)
        return resp.sum
    except rospy.ServiceException as e:
        rospy.logerr("服务调用失败: %s", e)
        return None


if __name__ == '__main__':
    if len(sys.argv) != 3:
        print("用法: add_two_ints_client.py <整数a> <整数b>")
        sys.exit(1)
    try:
        a = int(sys.argv[1])
        b = int(sys.argv[2])
    except ValueError:
        print("参数必须是整数，例如: add_two_ints_client.py 12 30")
        sys.exit(1)

    rospy.init_node('add_two_ints_client')
    print("发送请求: a=%d, b=%d" % (a, b))
    s = add_two_ints_client(a, b)
    if s is not None:
        print("收到响应: sum=%d" % s)
