#!/usr/bin/env python3
# Software License Agreement (BSD License)
#
# Copyright (c) 2021, UFACTORY, Inc.
# All rights reserved.
#
# xArm7 MoveIt launch with multiple planners: OMPL, CHOMP, Pilz Industrial Motion Planner
# This launch file uses real hardware for actual robot control

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    robot_ip = LaunchConfiguration('robot_ip')
    hw_ns = LaunchConfiguration('hw_ns', default='xarm')
    default_planner = LaunchConfiguration('default_planner', default='ompl')
    add_gripper = LaunchConfiguration('add_gripper', default=False)
    add_vacuum_gripper = LaunchConfiguration('add_vacuum_gripper', default=False)
    add_bio_gripper = LaunchConfiguration('add_bio_gripper', default=False)
    velocity_control = LaunchConfiguration('velocity_control', default=False)

    # robot moveit multi-planner launch with real hardware
    robot_moveit_multi_planner_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(PathJoinSubstitution([
            FindPackageShare('xarm_moveit_config'), 'launch', '_robot_moveit_multi_planner.launch.py'
        ])),
        launch_arguments={
            'dof': '7',
            'robot_type': 'xarm',
            'hw_ns': hw_ns,
            'no_gui_ctrl': 'false',
            'default_planner': default_planner,
            'add_gripper': add_gripper,
            'add_vacuum_gripper': add_vacuum_gripper,
            'add_bio_gripper': add_bio_gripper,
            'velocity_control': velocity_control,
            # Real hardware settings
            'ros2_control_plugin': 'uf_robot_hardware/UFRobotSystemHardware',
            'controllers_name': 'controllers',
            'moveit_controller_manager_key': 'moveit_simple_controller_manager',
            'moveit_controller_manager_value': 'moveit_simple_controller_manager/MoveItSimpleControllerManager',
        }.items(),
    )

    return LaunchDescription([
        DeclareLaunchArgument('robot_ip', description='IP address of the xArm robot'),
        DeclareLaunchArgument('hw_ns', default_value='xarm', description='Hardware namespace'),
        DeclareLaunchArgument('default_planner', default_value='ompl',
                             description='Default planning pipeline: ompl, chomp, or pilz'),
        DeclareLaunchArgument('add_gripper', default_value='false', description='Add xArm gripper'),
        DeclareLaunchArgument('add_vacuum_gripper', default_value='false', description='Add vacuum gripper'),
        DeclareLaunchArgument('add_bio_gripper', default_value='false', description='Add bio gripper'),
        DeclareLaunchArgument('velocity_control', default_value='false', description='Use velocity control mode'),
        robot_moveit_multi_planner_launch
    ])
