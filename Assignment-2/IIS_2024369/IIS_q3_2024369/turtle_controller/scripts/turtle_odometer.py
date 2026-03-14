#!/usr/bin/env python

import rospy
from turtlesim.msg import Pose
import math
import time

# Initialising variable to store the previous position of the turtle
position_previous=None
# To track the total distance travelled
total=0.0
last_log=time.time()

def update_pose(data):
    global position_previous
    global total
    global last_log

    if position_previous is not None:
        change_in_x=data.x-position_previous.x
        change_in_y=data.y-position_previous.y

        # Euclidean Distance
        dis=math.sqrt(change_in_x**2 + change_in_y**2)

        # Calculating Total distance..
        total+=dis
    
    # Updating the previous position to current position
    position_previous=data

    # Printing the total distance
    rospy.loginfo("Total Distance: ",total)

# Initialising the node
rospy.init_node('turtle_odometer',anonymous=True)
# Subscribe to the turtle pose updates
rospy.Subscriber('/turtle1/pose', Pose, update_pose)
# To keep the node running:
rospy.spin()
