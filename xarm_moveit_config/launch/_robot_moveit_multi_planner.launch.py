#!/usr/bin/env python3
# Software License Agreement (BSD License)
#
# Copyright (c) 2021, UFACTORY, Inc.
# All rights reserved.
#
# Author: Vinman <vinman.wen@ufactory.cc> <vinman.cub@gmail.com>
# Modified to support multiple planners: OMPL, CHOMP, Pilz Industrial Motion Planner

import os
from ament_index_python import get_package_share_directory
from launch.launch_description_sources import load_python_launch_file_as_module
from launch import LaunchDescription
from launch.actions import OpaqueFunction
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.actions import RegisterEventHandler, EmitEvent
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown


def launch_setup(context, *args, **kwargs):
    prefix = LaunchConfiguration('prefix', default='')
    hw_ns = LaunchConfiguration('hw_ns', default='xarm')
    limited = LaunchConfiguration('limited', default=True)
    effort_control = LaunchConfiguration('effort_control', default=False)
    velocity_control = LaunchConfiguration('velocity_control', default=False)
    add_gripper = LaunchConfiguration('add_gripper', default=False)
    add_vacuum_gripper = LaunchConfiguration('add_vacuum_gripper', default=False)
    add_bio_gripper = LaunchConfiguration('add_bio_gripper', default=False)
    dof = LaunchConfiguration('dof', default=7)
    robot_type = LaunchConfiguration('robot_type', default='xarm')
    no_gui_ctrl = LaunchConfiguration('no_gui_ctrl', default=False)
    ros2_control_plugin = LaunchConfiguration('ros2_control_plugin', default='uf_robot_hardware/UFRobotFakeSystemHardware')
    controllers_name = LaunchConfiguration('controllers_name', default='fake_controllers')
    moveit_controller_manager_key = LaunchConfiguration('moveit_controller_manager_key', default='moveit_fake_controller_manager')
    moveit_controller_manager_value = LaunchConfiguration('moveit_controller_manager_value', default='moveit_fake_controller_manager/MoveItFakeControllerManager')

    add_realsense_d435i = LaunchConfiguration('add_realsense_d435i', default=False)
    add_d435i_links = LaunchConfiguration('add_d435i_links', default=True)
    model1300 = LaunchConfiguration('model1300', default=False)

    attach_to = LaunchConfiguration('attach_to', default='world')
    attach_xyz = LaunchConfiguration('attach_xyz', default='"0 0 0"')
    attach_rpy = LaunchConfiguration('attach_rpy', default='"0 0 0"')

    add_other_geometry = LaunchConfiguration('add_other_geometry', default=False)
    geometry_type = LaunchConfiguration('geometry_type', default='box')
    geometry_mass = LaunchConfiguration('geometry_mass', default=0.1)
    geometry_height = LaunchConfiguration('geometry_height', default=0.1)
    geometry_radius = LaunchConfiguration('geometry_radius', default=0.1)
    geometry_length = LaunchConfiguration('geometry_length', default=0.1)
    geometry_width = LaunchConfiguration('geometry_width', default=0.1)
    geometry_mesh_filename = LaunchConfiguration('geometry_mesh_filename', default='')
    geometry_mesh_origin_xyz = LaunchConfiguration('geometry_mesh_origin_xyz', default='"0 0 0"')
    geometry_mesh_origin_rpy = LaunchConfiguration('geometry_mesh_origin_rpy', default='"0 0 0"')
    geometry_mesh_tcp_xyz = LaunchConfiguration('geometry_mesh_tcp_xyz', default='"0 0 0"')
    geometry_mesh_tcp_rpy = LaunchConfiguration('geometry_mesh_tcp_rpy', default='"0 0 0"')

    kinematics_suffix = LaunchConfiguration('kinematics_suffix', default='')

    # Multi-planner configuration
    default_planner = LaunchConfiguration('default_planner', default='ompl')

    use_sim_time = LaunchConfiguration('use_sim_time', default=False)

    moveit_config_package_name = 'xarm_moveit_config'
    xarm_type = '{}{}'.format(robot_type.perform(context), dof.perform(context) if robot_type.perform(context) in ('xarm', 'lite') else '')

    package_dir = get_package_share_directory(moveit_config_package_name)

    # robot_description_parameters
    # xarm_moveit_config/launch/lib/robot_moveit_config_lib.py
    mod = load_python_launch_file_as_module(os.path.join(get_package_share_directory(moveit_config_package_name), 'launch', 'lib', 'robot_moveit_config_lib.py'))
    get_xarm_robot_description_parameters = getattr(mod, 'get_xarm_robot_description_parameters')
    robot_description_parameters = get_xarm_robot_description_parameters(
        xacro_urdf_file=PathJoinSubstitution([FindPackageShare('xarm_description'), 'urdf', 'xarm_device.urdf.xacro']),
        xacro_srdf_file=PathJoinSubstitution([FindPackageShare('xarm_moveit_config'), 'srdf', 'xarm.srdf.xacro']),
        urdf_arguments={
            'prefix': prefix,
            'hw_ns': hw_ns.perform(context).strip('/'),
            'limited': limited,
            'effort_control': effort_control,
            'velocity_control': velocity_control,
            'add_gripper': add_gripper,
            'add_vacuum_gripper': add_vacuum_gripper,
            'add_bio_gripper': add_bio_gripper,
            'dof': dof,
            'robot_type': robot_type,
            'ros2_control_plugin': ros2_control_plugin,
            'add_realsense_d435i': add_realsense_d435i,
            'add_d435i_links': add_d435i_links,
            'model1300': model1300,
            'attach_to': attach_to,
            'attach_xyz': attach_xyz,
            'attach_rpy': attach_rpy,
            'add_other_geometry': add_other_geometry,
            'geometry_type': geometry_type,
            'geometry_mass': geometry_mass,
            'geometry_height': geometry_height,
            'geometry_radius': geometry_radius,
            'geometry_length': geometry_length,
            'geometry_width': geometry_width,
            'geometry_mesh_filename': geometry_mesh_filename,
            'geometry_mesh_origin_xyz': geometry_mesh_origin_xyz,
            'geometry_mesh_origin_rpy': geometry_mesh_origin_rpy,
            'geometry_mesh_tcp_xyz': geometry_mesh_tcp_xyz,
            'geometry_mesh_tcp_rpy': geometry_mesh_tcp_rpy,
            'kinematics_suffix': kinematics_suffix,
        },
        srdf_arguments={
            'prefix': prefix,
            'dof': dof,
            'robot_type': robot_type,
            'add_gripper': add_gripper,
            'add_vacuum_gripper': add_vacuum_gripper,
            'add_bio_gripper': add_bio_gripper,
            'add_other_geometry': add_other_geometry,
        },
        arguments={
            'context': context,
            'xarm_type': xarm_type,
        }
    )

    load_yaml = getattr(mod, 'load_yaml')
    controllers_yaml = load_yaml(moveit_config_package_name, 'config', xarm_type, '{}.yaml'.format(controllers_name.perform(context)))
    ompl_planning_yaml = load_yaml(moveit_config_package_name, 'config', xarm_type, 'ompl_planning.yaml')
    kinematics_yaml = robot_description_parameters['robot_description_kinematics']
    joint_limits_yaml = robot_description_parameters.get('robot_description_planning', None)

    # Load CHOMP configuration
    chomp_planning_yaml = load_yaml(moveit_config_package_name, 'config', xarm_type, 'chomp_planning.yaml')
    if not chomp_planning_yaml:
        chomp_planning_yaml = load_yaml(moveit_config_package_name, 'config', 'moveit_configs', 'chomp_planning.yaml')

    # Load STOMP configuration
    stomp_planning_yaml = load_yaml(moveit_config_package_name, 'config', xarm_type, 'stomp_planning.yaml')
    if not stomp_planning_yaml:
        stomp_planning_yaml = load_yaml(moveit_config_package_name, 'config', 'moveit_configs', 'stomp_planning.yaml')

    # Load Pilz configuration
    pilz_planning_yaml = load_yaml(moveit_config_package_name, 'config', xarm_type, 'pilz_industrial_motion_planner_planning.yaml')
    pilz_cartesian_limits_yaml = load_yaml(moveit_config_package_name, 'config', xarm_type, 'pilz_cartesian_limits.yaml')

    if add_gripper.perform(context) in ('True', 'true'):
        gripper_controllers_yaml = load_yaml(moveit_config_package_name, 'config', '{}_gripper'.format(robot_type.perform(context)), '{}.yaml'.format(controllers_name.perform(context)))
        gripper_ompl_planning_yaml = load_yaml(moveit_config_package_name, 'config', '{}_gripper'.format(robot_type.perform(context)), 'ompl_planning.yaml')
        gripper_joint_limits_yaml = load_yaml(moveit_config_package_name, 'config', '{}_gripper'.format(robot_type.perform(context)), 'joint_limits.yaml')

        if gripper_controllers_yaml and 'controller_names' in gripper_controllers_yaml:
            for name in gripper_controllers_yaml['controller_names']:
                if name in gripper_controllers_yaml:
                    if name not in controllers_yaml['controller_names']:
                        controllers_yaml['controller_names'].append(name)
                    controllers_yaml[name] = gripper_controllers_yaml[name]
        if gripper_ompl_planning_yaml:
            ompl_planning_yaml.update(gripper_ompl_planning_yaml)
        if joint_limits_yaml and gripper_joint_limits_yaml:
            joint_limits_yaml['joint_limits'].update(gripper_joint_limits_yaml['joint_limits'])
    elif add_bio_gripper.perform(context) in ('True', 'true'):
        gripper_controllers_yaml = load_yaml(moveit_config_package_name, 'config', 'bio_gripper', '{}.yaml'.format(controllers_name.perform(context)))
        gripper_ompl_planning_yaml = load_yaml(moveit_config_package_name, 'config', 'bio_gripper', 'ompl_planning.yaml')
        gripper_joint_limits_yaml = load_yaml(moveit_config_package_name, 'config', 'bio_gripper', 'joint_limits.yaml')

        if gripper_controllers_yaml and 'controller_names' in gripper_controllers_yaml:
            for name in gripper_controllers_yaml['controller_names']:
                if name in gripper_controllers_yaml:
                    if name not in controllers_yaml['controller_names']:
                        controllers_yaml['controller_names'].append(name)
                    controllers_yaml[name] = gripper_controllers_yaml[name]
        if gripper_ompl_planning_yaml:
            ompl_planning_yaml.update(gripper_ompl_planning_yaml)
        if joint_limits_yaml and gripper_joint_limits_yaml:
            joint_limits_yaml['joint_limits'].update(gripper_joint_limits_yaml['joint_limits'])

    add_prefix_to_moveit_params = getattr(mod, 'add_prefix_to_moveit_params')
    add_prefix_to_moveit_params(
        controllers_yaml=controllers_yaml, ompl_planning_yaml=ompl_planning_yaml,
        kinematics_yaml=kinematics_yaml, joint_limits_yaml=joint_limits_yaml,
        prefix=prefix.perform(context))

    # Get the default planner from launch configuration
    default_planner_value = default_planner.perform(context)

    # Multi-Planner Planning Configuration
    # Available pipelines: ompl, chomp, stomp, pilz
    if os.environ.get('ROS_DISTRO', '') > 'iron':
        # ROS2 Jazzy and later use new planning pipeline format
        planning_pipeline_config = {
            'default_planning_pipeline': default_planner_value,
            'planning_pipelines': ['ompl', 'chomp', 'stomp', 'pilz'],
            # OMPL Pipeline
            'ompl': {
                'planning_plugins': ['ompl_interface/OMPLPlanner'],
                'request_adapters': [
                    'default_planning_request_adapters/ResolveConstraintFrames',
                    'default_planning_request_adapters/ValidateWorkspaceBounds',
                    'default_planning_request_adapters/CheckStartStateBounds',
                    'default_planning_request_adapters/CheckStartStateCollision',
                ],
                'response_adapters': [
                    'default_planning_response_adapters/AddTimeOptimalParameterization',
                    'default_planning_response_adapters/ValidateSolution',
                    'default_planning_response_adapters/DisplayMotionPath',
                ],
            },
            # CHOMP Pipeline
            'chomp': {
                'planning_plugins': ['chomp_interface/CHOMPPlanner'],
                'request_adapters': [
                    'default_planning_request_adapters/ResolveConstraintFrames',
                    'default_planning_request_adapters/ValidateWorkspaceBounds',
                    'default_planning_request_adapters/CheckStartStateBounds',
                    'default_planning_request_adapters/CheckStartStateCollision',
                ],
                'response_adapters': [
                    'default_planning_response_adapters/AddTimeOptimalParameterization',
                    'default_planning_response_adapters/ValidateSolution',
                    'default_planning_response_adapters/DisplayMotionPath',
                ],
            },
            # STOMP Pipeline
            'stomp': {},
            # Pilz Pipeline
            'pilz': {
                'planning_plugins': ['pilz_industrial_motion_planner/CommandPlanner'],
                'request_adapters': [
                    'default_planning_request_adapters/ResolveConstraintFrames',
                    'default_planning_request_adapters/ValidateWorkspaceBounds',
                    'default_planning_request_adapters/CheckStartStateBounds',
                    'default_planning_request_adapters/CheckStartStateCollision',
                ],
                'response_adapters': [
                    'default_planning_response_adapters/AddTimeOptimalParameterization',
                    'default_planning_response_adapters/ValidateSolution',
                    'default_planning_response_adapters/DisplayMotionPath',
                ],
            },
        }
    else:
        # ROS2 Humble/Iron format
        planning_pipeline_config = {
            'default_planning_pipeline': default_planner_value,
            'planning_pipelines': ['ompl', 'chomp', 'stomp', 'pilz'],
            # OMPL Pipeline
            'ompl': {
                'planning_plugin': 'ompl_interface/OMPLPlanner',
                'request_adapters': """default_planner_request_adapters/AddTimeOptimalParameterization default_planner_request_adapters/FixWorkspaceBounds default_planner_request_adapters/FixStartStateBounds default_planner_request_adapters/FixStartStateCollision default_planner_request_adapters/FixStartStatePathConstraints""",
                'start_state_max_bounds_error': 0.1,
            },
            # CHOMP Pipeline
            'chomp': {
                'planning_plugin': 'chomp_interface/CHOMPPlanner',
                'request_adapters': """default_planner_request_adapters/AddTimeOptimalParameterization default_planner_request_adapters/ResolveConstraintFrames default_planner_request_adapters/FixWorkspaceBounds default_planner_request_adapters/FixStartStateBounds default_planner_request_adapters/FixStartStateCollision default_planner_request_adapters/FixStartStatePathConstraints""",
                'start_state_max_bounds_error': 0.1,
            },
            # STOMP Pipeline
            'stomp': {},
            # Pilz Pipeline
            'pilz': {
                'planning_plugin': 'pilz_industrial_motion_planner/CommandPlanner',
                'request_adapters': """default_planner_request_adapters/FixWorkspaceBounds default_planner_request_adapters/FixStartStateBounds default_planner_request_adapters/FixStartStateCollision default_planner_request_adapters/SetMaxCartesianEndEffectorSpeed""",
                'start_state_max_bounds_error': 0.1,
            },
        }

    # Load STOMP pipeline config from YAML (only pipeline-related keys)
    if stomp_planning_yaml:
        stomp_pipeline_keys = ['planning_plugins', 'planning_plugin', 'request_adapters', 'response_adapters', 'start_state_max_bounds_error']
        for key in stomp_pipeline_keys:
            if key in stomp_planning_yaml:
                planning_pipeline_config['stomp'][key] = stomp_planning_yaml[key]

    # Add planner-specific parameters
    planning_pipeline_config['ompl'].update(ompl_planning_yaml)

    if chomp_planning_yaml:
        # Extract CHOMP-specific parameters (exclude plugin/adapter settings that are already set)
        chomp_params = {k: v for k, v in chomp_planning_yaml.items()
                       if k not in ['planning_plugin', 'request_adapters', 'start_state_max_bounds_error']}
        planning_pipeline_config['chomp'].update(chomp_params)

    # STOMP parameters (stomp_moveit namespace) need to be at root level for the planner to find them
    stomp_config = {}
    if stomp_planning_yaml and 'stomp_moveit' in stomp_planning_yaml:
        stomp_config = {'stomp_moveit': stomp_planning_yaml['stomp_moveit']}

    if pilz_planning_yaml:
        pilz_params = {k: v for k, v in pilz_planning_yaml.items()
                      if k not in ['planning_plugin', 'request_adapters', 'start_state_max_bounds_error']}
        planning_pipeline_config['pilz'].update(pilz_params)

    # Add Pilz cartesian limits to robot description
    if pilz_cartesian_limits_yaml:
        robot_description_parameters['robot_description_planning'].update(pilz_cartesian_limits_yaml)

    # Pilz Capabilities for sequence planning
    pilz_capabilities = {
        'capabilities': 'pilz_industrial_motion_planner/MoveGroupSequenceAction pilz_industrial_motion_planner/MoveGroupSequenceService',
    }

    # Moveit controllers Configuration
    moveit_controllers = {
        moveit_controller_manager_key.perform(context): controllers_yaml,
        'moveit_controller_manager': moveit_controller_manager_value.perform(context),
    }

    # Trajectory Execution Configuration
    trajectory_execution = {
        'moveit_manage_controllers': True,
        'trajectory_execution.allowed_execution_duration_scaling': 1.2,
        'trajectory_execution.allowed_goal_duration_margin': 0.5,
        'trajectory_execution.allowed_start_tolerance': 0.01,
        'trajectory_execution.execution_duration_monitoring': False
    }

    plan_execution = {
        'plan_execution.record_trajectory_state_frequency': 10.0,
    }

    planning_scene_monitor_parameters = {
        'publish_planning_scene': True,
        'publish_geometry_updates': True,
        'publish_state_updates': True,
        'publish_transforms_updates': True,
    }

    # Start the actual move_group node/action server
    move_group_node = Node(
        package='moveit_ros_move_group',
        executable='move_group',
        output='screen',
        parameters=[
            robot_description_parameters,
            planning_pipeline_config,
            stomp_config,
            trajectory_execution,
            plan_execution,
            moveit_controllers,
            planning_scene_monitor_parameters,
            pilz_capabilities,
            {'use_sim_time': use_sim_time},
        ],
    )

    # rviz with moveit configuration
    rviz_config_file = PathJoinSubstitution([FindPackageShare(moveit_config_package_name), 'rviz', 'planner.rviz' if no_gui_ctrl.perform(context) == 'true' else 'moveit.rviz'])
    rviz2_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_file],
        parameters=[
            robot_description_parameters,
            planning_pipeline_config,
            stomp_config,
            {'use_sim_time': use_sim_time},
        ],
        remappings=[
            ('/tf', 'tf'),
            ('/tf_static', 'tf_static'),
        ]
    )

    xyz = attach_xyz.perform(context)[1:-1].split(' ')
    rpy = attach_rpy.perform(context)[1:-1].split(' ')
    args = xyz + rpy + [attach_to.perform(context), '{}link_base'.format(prefix.perform(context))]

    # Static TF
    static_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='static_transform_publisher',
        output='screen',
        arguments=args,
        parameters=[{'use_sim_time': use_sim_time}],
    )

    return [
        RegisterEventHandler(event_handler=OnProcessExit(
            target_action=rviz2_node,
            on_exit=[EmitEvent(event=Shutdown())]
        )),
        rviz2_node,
        static_tf,
        move_group_node,
    ]


def generate_launch_description():
    return LaunchDescription([
        OpaqueFunction(function=launch_setup)
    ])
