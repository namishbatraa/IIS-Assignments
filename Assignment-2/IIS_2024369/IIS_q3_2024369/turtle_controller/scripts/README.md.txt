Instructions:
1. Open Terminal in Ubuntu VirtualBox 18.04 if you are using windows 11.

2. Create Workspace first:
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws/
catkin_make
source devel/setup.bash

3. Copy turtle_controller into the src folder..
cd ~/catkin_ws/src --> you can paste here

4. Make the scripts executable
cd ~/catkin_ws/src/turtle_controller/scripts
chmod +x turtle_navigator.py turtle_odometer.py

5. Build
cd ~/catkin_ws
catkin_make
source devel/setup.bash

Now open 3 terminals
1. rosrun turtlesim turtlesim_node
2. source ~/catkin_ws/devel/setup.bash
rosrun turtle_controller turtle_navigator.py
3.source ~/catkin_ws/devel/setup.bash
rosrun turtle_controller turtle_odometer.py
