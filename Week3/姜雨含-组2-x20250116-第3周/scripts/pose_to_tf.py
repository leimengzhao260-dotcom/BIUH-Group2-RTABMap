#!/usr/bin/env python3

import rospy
import tf
from turtlesim.msg import Pose

class PoseToTF:
    def __init__(self):
        self.initial_x = None
        self.initial_y = None
        self.br = tf.TransformBroadcaster()
        rospy.Subscriber('/turtle1/pose', Pose, self.pose_callback)

    def pose_callback(self, msg):
        if self.initial_x is None:
            self.initial_x = msg.x
            self.initial_y = msg.y

        x = msg.x - self.initial_x
        y = msg.y - self.initial_y

        self.br.sendTransform(
            (x, y, 0.0),
            tf.transformations.quaternion_from_euler(0, 0, msg.theta),
            rospy.Time.now(),
            'base_link',
            'odom'
        )

if __name__ == '__main__':
    rospy.init_node('pose_to_tf')
    PoseToTF()
    rospy.spin()
