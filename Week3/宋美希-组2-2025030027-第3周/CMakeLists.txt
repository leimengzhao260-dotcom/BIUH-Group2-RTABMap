cmake_minimum_required(VERSION 3.0.2)
project(beginner_tutorials)

## Week3：在 Week2 的 beginner_tutorials 功能包上增加服务接口（任务1）
find_package(catkin REQUIRED COMPONENTS
  roscpp
  rospy
  std_msgs
  message_generation
)

################################################
## Week3 任务1：服务定义 srv/AddTwoInts.srv   ##
################################################
add_service_files(
  FILES
  AddTwoInts.srv
)

## 生成 Python 可用的服务类型 beginner_tutorials.srv.AddTwoInts
generate_messages(
  DEPENDENCIES
  std_msgs
)

catkin_package(
  CATKIN_DEPENDS roscpp rospy std_msgs message_runtime
)

include_directories(
  ${catkin_INCLUDE_DIRS}
)

#############
## Install ##
#############

## Week3：安装本周的 Python 脚本
catkin_install_python(PROGRAMS
  scripts/add_two_ints_server.py
  scripts/add_two_ints_client.py
  scripts/pose_to_tf.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
