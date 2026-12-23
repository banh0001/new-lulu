# LULU robot — รันทุกอย่างบน Pi (ไม่ส่ง /scan, /tf ข้าม WiFi ให้ SLAM)
#   ros2 launch lulu_robot robot.launch.py            # base + lidar + ekf + slam
#   ros2 launch lulu_robot robot.launch.py nav:=true                       # สร้างแผนที่ + นำทางไปพร้อมกัน
#   ros2 launch lulu_robot robot.launch.py slam:=false nav:=true map:=$HOME/maps/room1.yaml   # นำทางบนแผนที่ที่เซฟไว้ (AMCL)
#   ros2 launch lulu_robot robot.launch.py slam:=false                     # base อย่างเดียว
# ทุก node ที่คุยกับฮาร์ดแวร์ตั้ง respawn ไว้: ถ้าหลุด/ตาย จะเปิดใหม่เองใน 2-3 วิ
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.substitutions import PythonExpression
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg = FindPackageShare('lulu_robot')
    ekf_yaml = PathJoinSubstitution([pkg, 'config', 'ekf.yaml'])
    slam_yaml = PathJoinSubstitution([pkg, 'config', 'slam.yaml'])
    nav_yaml = LaunchConfiguration('nav_params')
    nav2_launch = PathJoinSubstitution([FindPackageShare('nav2_bringup'), 'launch'])
    LC = LaunchConfiguration

    return LaunchDescription([
        DeclareLaunchArgument('base_port', default_value='/dev/tty_esp32'),
        DeclareLaunchArgument('lidar_port', default_value='/dev/tty_lidar'),
        DeclareLaunchArgument('slam', default_value='true',
                              description='รัน slam_toolbox บน Pi'),
        DeclareLaunchArgument('nav_params',
                              default_value=PathJoinSubstitution([pkg, 'config', 'nav2_mecanum.yaml']),
                              description='ไฟล์ Nav2 (default = แมคคานัม, ค่าเดิมอยู่ที่ nav2_params.yaml)'),
        DeclareLaunchArgument('nav', default_value='false',
                              description='รัน Nav2 บน Pi'),
        DeclareLaunchArgument('map', default_value=PathJoinSubstitution([pkg, 'maps', 'mymap.yaml']),
                              description='แผนที่สำหรับโหมด slam:=false nav:=true'),

        # 1) ESP32 (micro-ROS) — respawn ถ้าสาย/บอร์ดรีเซ็ต
        Node(package='micro_ros_agent', executable='micro_ros_agent',
             name='micro_ros_agent', output='screen',
             arguments=['serial', '--dev', LC('base_port'), '--baudrate', '921600'],
             respawn=True, respawn_delay=2.0),

        # 2) URDF -> TF (base_footprint -> laser, wheels)
        IncludeLaunchDescription(PythonLaunchDescriptionSource(PathJoinSubstitution(
            [FindPackageShare('lulugang_description'), 'launch', 'description.launch.py']))),

        # 3) RPLidar A1 — เรียก node ตรง ๆ เพื่อใส่ respawn (exit 255/timeout จะเปิดใหม่เอง)
        Node(package='sllidar_ros2', executable='sllidar_node', name='sllidar_node',
             output='screen',
             parameters=[{'channel_type': 'serial', 'serial_port': LC('lidar_port'),
                          'serial_baudrate': 115200, 'frame_id': 'laser',
                          'inverted': False, 'angle_compensate': True,
                          'scan_mode': 'Sensitivity'}],
             respawn=True, respawn_delay=3.0),

        # 4) EKF: odom/unfiltered + imu/data -> /odom + TF odom->base_footprint
        Node(package='robot_localization', executable='ekf_node',
             name='ekf_filter_node', output='screen',
             parameters=[ekf_yaml],
             remappings=[('odometry/filtered', '/odom')],
             respawn=True, respawn_delay=2.0),

        # 5) SLAM บน Pi — ได้ /scan และ /tf ตรงจากเครื่อง ไม่ผ่าน WiFi
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(PathJoinSubstitution(
                [FindPackageShare('slam_toolbox'), 'launch', 'online_async_launch.py'])),
            launch_arguments={'slam_params_file': slam_yaml,
                              'use_sim_time': 'false'}.items(),
            condition=IfCondition(LC('slam'))),

        # 6a) Nav2 ระหว่างทำแผนที่ (slam:=true nav:=true) — map มาจาก slam_toolbox
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(PathJoinSubstitution([nav2_launch, 'navigation_launch.py'])),
            launch_arguments={'params_file': nav_yaml, 'use_sim_time': 'false',
                              'autostart': 'true'}.items(),
            condition=IfCondition(PythonExpression(["'", LC('nav'), "' == 'true' and '", LC('slam'), "' == 'true'"]))),

        # 6b) Nav2 บนแผนที่ที่เซฟไว้ (slam:=false nav:=true) — map_server + AMCL + navigation
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(PathJoinSubstitution([nav2_launch, 'bringup_launch.py'])),
            launch_arguments={'params_file': nav_yaml, 'map': LC('map'), 'slam': 'False',
                              'use_sim_time': 'false', 'autostart': 'true'}.items(),
            condition=IfCondition(PythonExpression(["'", LC('nav'), "' == 'true' and '", LC('slam'), "' != 'true'"]))),
    ])
