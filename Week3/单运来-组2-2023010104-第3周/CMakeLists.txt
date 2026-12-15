cmake_minimum_required(VERSION 3.0.2)
project(beginner_tutorials)
find_package(catkin REQUIRED COMPONENTS message_generation rospy geometry_msgs tf2_ros turtlesim)
add_service_files(FILES AddTwoInts.srv)
generate_messages()
catkin_package(CATKIN_DEPENDS message_runtime rospy geometry_msgs tf2_ros turtlesim)
catkin_install_python(PROGRAMS scripts/add_two_ints_server.py scripts/add_two_ints_client.py
  scripts/pose_to_tf.py scripts/sensor_frames.py DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION})
install(DIRECTORY launch urdf worlds rviz DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION})
