#!/usr/bin/env python3
#
# Copyright 2019 Open Source Robotics Foundation, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
# Author: Darby Lim

#!/usr/bin/env python3
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

TURTLEBOT3_MODEL = os.environ.get('TURTLEBOT3_MODEL', 'waffle')

ROBOTS = [
    {'name': 'tb1'},
    {'name': 'tb2'},
]

def generate_launch_description():
    tb3_nav2_dir = get_package_share_directory('turtlebot3_navigation2')

    default_map_path = os.path.join(tb3_nav2_dir, 'map', 'map.yaml')
    default_params_file = os.path.join(tb3_nav2_dir, 'param', f'{TURTLEBOT3_MODEL}.yaml')
    rviz_config_path = os.path.join(tb3_nav2_dir, 'rviz', 'tb3_navigation2.rviz')

    map_path = LaunchConfiguration('map', default=default_map_path)
    params_path = LaunchConfiguration('params_file', default=default_params_file)
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')

    ld = LaunchDescription([
        DeclareLaunchArgument('map', default_value=default_map_path),
        DeclareLaunchArgument('params_file', default_value=default_params_file),
        DeclareLaunchArgument('use_sim_time', default_value='true'),
    ])

    for robot in ROBOTS:
        robot_name = robot['name']
        namespace = f'/{robot_name}'

        nav2_launch = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    get_package_share_directory('nav2_bringup'),
                    'launch',
                    'bringup_launch.py'
                )
            ),
            launch_arguments={
                'map': map_path,
                'use_sim_time': use_sim_time,
                'params_file': params_path,
                'use_namespace': 'true',
                'namespace': robot_name,
            }.items()
        )

        rviz_node = Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            namespace=namespace,
            arguments=['-d', rviz_config_path],
            parameters=[{'use_sim_time': use_sim_time}],
            remappings=[('/tf', 'tf'), ('/tf_static', 'tf_static')],
            output='screen'
        )

        ld.add_action(nav2_launch)
        ld.add_action(rviz_node)

    return ld