#!/usr/bin/env python3
import argparse

import rospy
from beginner_tutorials.srv import AddTwoInts


def int64(value):
    number = int(value)
    if not -(2**63) <= number < 2**63:
        raise argparse.ArgumentTypeError("value outside int64 range")
    return number


def main():
    parser = argparse.ArgumentParser(description="Request a sum from /add_two_ints")
    parser.add_argument("a", type=int64)
    parser.add_argument("b", type=int64)
    args = parser.parse_args(rospy.myargv()[1:])
    rospy.init_node("add_two_ints_client", anonymous=True)
    try:
        rospy.wait_for_service("/add_two_ints", timeout=10)
        add = rospy.ServiceProxy("/add_two_ints", AddTwoInts)
        response = add(args.a, args.b)
    except (rospy.ROSException, rospy.ServiceException) as error:
        raise SystemExit(str(error))
    print(f"{args.a} + {args.b} = {response.sum}")


if __name__ == "__main__":
    main()
