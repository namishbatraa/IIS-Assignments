#!/usr/bin/env python

import rospy
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
import math

# Mentioning Target Coordinates
xt=5.0
yt=5.0

# Initialising the pose and publisher variable globally
pose=Pose()
velocity_publisher=None

# Creating Function to update turtle's position
def update_pose(data):
    global pose
    # Updating pose with new data
    pose=data

# Creating Function to move the turtle
def move():
    global pose, velocity_publisher

    # Initialising the velocity message
    message=Twist()
    # Setting loop rate to 10hz
    rate=rospy.Rate(10)

    # Keep running the code until the node is shut down
    while not rospy.is_shutdown():
        # Euclidean Distance
        euc_distance=math.sqrt((xt-pose.x)**2 + (yt-pose.y)**2)

        # Threshold=0.1
        if euc_distance < 0.1:
            # Stop linear motion and rotation
            message.linear.x=0
            message.angular.z=0
            # Sending stop command
            velocity_publisher.publish(message)
            # Printing status
            rospy.loginfo("Target Reached!")
            break

        # Proportional Controller
        message.linear.x=1.5*euc_distance
        # Angle to Goal
        goal=math.atan2(yt-pose.y,xt-pose.x)
        # Angular Speed
        message.angular.z=6*(goal-pose.theta)

        # Send velocity command
        velocity_publisher.publish(message)
        # Sleep (Wait)
        rate.sleep()

# Initialising the node
rospy.init_node('turtle_navigator', anonymous=True)
velocity_publisher = rospy.Publisher('/turtle1/cmd_vel', Twist, queue_size=10)
# Subscribing the node
rospy.Subscriber('/turtle1/pose', Pose, update_pose)
# Start Moving the node...
move()

