#!/usr/bin/env python3
# hello_ros.py：最简单的 ROS 节点，打印 Hello World
import rospy


def main():
    rospy.init_node('hello_ros')
    rospy.loginfo("Hello World!")
    rospy.loginfo("Hello, ROS Noetic!")


if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
