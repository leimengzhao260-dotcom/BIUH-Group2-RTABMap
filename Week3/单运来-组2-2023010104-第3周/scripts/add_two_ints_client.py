#!/usr/bin/env python3
import argparse
import rospy
from beginner_tutorials.srv import AddTwoInts


def int64(value):
    result = int(value)
    if not -(1 << 63) <= result < (1 << 63):
        raise argparse.ArgumentTypeError("expected an int64")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("a", type=int64)
    parser.add_argument("b", type=int64)
    args = parser.parse_args(rospy.myargv()[1:])
    rospy.init_node("add_two_ints_client", anonymous=True)
    try:
        rospy.wait_for_service("/add_two_ints", timeout=5)
        response = rospy.ServiceProxy("/add_two_ints", AddTwoInts)(args.a, args.b)
    except (rospy.ROSException, rospy.ServiceException) as error:
        parser.exit(1, f"{error}\n")
    print(f"{args.a} + {args.b} = {response.sum}")
