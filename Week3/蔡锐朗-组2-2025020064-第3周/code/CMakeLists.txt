cmake_minimum_required(VERSION 3.0.2)
project(beginner_tutorials)

find_package(catkin REQUIRED COMPONENTS
  rospy
  std_msgs
  message_generation
)

add_service_files(
  FILES
  AddTwoInts.srv
)

generate_messages(
  DEPENDENCIES
  std_msgs
)

catkin_package(
  CATKIN_DEPENDS rospy std_msgs message_runtime
)

catkin_install_python(PROGRAMS
  scripts/add_two_int_client.py
  scripts/add_two_int_server.py
  scripts/pose_to_tf.py
  scripts/static_tf.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
