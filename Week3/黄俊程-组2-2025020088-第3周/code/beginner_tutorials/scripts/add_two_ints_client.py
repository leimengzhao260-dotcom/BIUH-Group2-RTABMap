#!/usr/bin/env python3
# add_two_ints_client.py：两整数求和客户端
# 从命令行读取两个整数，等待服务可用后发送请求，并打印服务端返回的结果
import sys

import rospy
from beginner_tutorials.srv import AddTwoInts


def add_two_ints_client(x, y):
    # 客户端也有自己的节点名，init_node 之后 rospy.logXXX 才会输出到终端
    rospy.init_node('add_two_ints_client', anonymous=True)
    # 阻塞等待服务端上线，避免客户端先启动时报 ServiceException
    rospy.wait_for_service('add_two_ints')
    try:
        # ServiceProxy 把服务名和服务类型绑定成一个可调用的对象
        add_two_ints = rospy.ServiceProxy('add_two_ints', AddTwoInts)
        rospy.loginfo("发送请求: a=%d, b=%d", x, y)
        resp = add_two_ints(x, y)          # 这一步在等服务端的响应
        rospy.loginfo("收到响应: %d + %d = %d", x, y, resp.sum)
        return resp.sum
    except rospy.ServiceException as e:
        rospy.logerr("服务调用失败: %s", e)


if __name__ == '__main__':
    if len(sys.argv) == 3:
        x = int(sys.argv[1])
        y = int(sys.argv[2])
    else:
        print("用法: rosrun beginner_tutorials add_two_ints_client.py <a> <b>")
        sys.exit(1)
    add_two_ints_client(x, y)
