#!/usr/bin/env python3
import argparse
import rospy
from beginner_tutorials.srv import AddTwoInts

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("a", type=int)
    parser.add_argument("b", type=int)
    args = parser.parse_args(rospy.myargv()[1:])
    rospy.init_node("add_two_ints_client", anonymous=True)
    rospy.wait_for_service("/add_two_ints", timeout=10)
    service = rospy.ServiceProxy("/add_two_ints", AddTwoInts)
    result = service(args.a, args.b)
    print(f"{args.a} + {args.b} = {result.sum}")
