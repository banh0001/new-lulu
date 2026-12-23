# ===================================================================
# บรรทัด import — เหมือนการ "นำเครื่องมือมาวางบนโต๊ะ" ก่อนทำงาน
# ===================================================================

from launch import LaunchDescription
# LaunchDescription คือ "กล่อง" ที่ใส่ทุกอย่างที่อยากให้ launch รัน
# ทุก launch file ต้องมีและต้อง return ออกไปเสมอ

from launch.actions import DeclareLaunchArgument, OpaqueFunction
# DeclareLaunchArgument = ประกาศตัวแปรที่รับจาก command line
#   เช่น: ros2 launch ... description.launch.py rviz:=true
#   'rviz' คือชื่อตัวแปร, 'true' คือค่าที่ส่งเข้ามา
#
# OpaqueFunction = ห่อ Python function ธรรมดาให้รันได้ใน launch system
#   ใช้เมื่อต้องการเขียน Python ปกติ (if/else, คำนวณ, สร้าง path)
#   เพราะ launch system ของ ROS2 ไม่ใช่ Python ทั่วไป

from launch.substitutions import LaunchConfiguration, Command, PathJoinSubstitution
# LaunchConfiguration = "ดึงค่า" ของตัวแปรที่ประกาศด้วย DeclareLaunchArgument มาใช้
#   เช่น LaunchConfiguration('rviz') → ได้ค่า 'true' หรือ 'false'
#
# Command = รันคำสั่ง shell แล้วเอา output มาใช้
#   เช่น Command(['xacro ', path]) → รัน "xacro /path/to/file.xacro"
#   แล้วเอา URDF text ที่ได้มาใส่ใน robot_description
#
# PathJoinSubstitution = ต่อ path หลายชิ้นเข้าด้วยกัน
#   เช่น ['share', 'urdf', 'robot.xacro'] → 'share/urdf/robot.xacro'
#   ทำงานตอน launch จริง ไม่ใช่ตอน import ไฟล์

from launch.conditions import IfCondition
# IfCondition = เงื่อนไข "รัน node นี้ก็ต่อเมื่อ..."
#   รับค่า 'true' หรือ 'false' แล้วตัดสินใจว่าจะรัน node ไหม

from launch_ros.actions import Node
# Node = สั่งรัน ROS2 node หนึ่งตัว
#   ระบุ package, ชื่อโปรแกรม, ชื่อ node, parameters ฯลฯ

from launch_ros.substitutions import FindPackageShare
# FindPackageShare = หาโฟลเดอร์ share/ ของ package ที่ install ไว้
#   เช่น FindPackageShare('lulugang_description')
#   → '/home/user/lulugang/install/lulugang_description/share/lulugang_description'
#   ใช้เพื่อหา path ของไฟล์ที่เราสร้างและ install ไว้

from launch_ros.parameter_descriptions import ParameterValue
# ParameterValue = ห่อค่าให้ ROS2 รู้ว่าชนิดข้อมูลคืออะไร
#   ในที่นี้บอกว่า robot_description เป็น string (ไม่ใช่ int หรือ bool)


# ===================================================================
# launch_setup — ฟังก์ชันที่รันตอน launch time จริงๆ
# ===================================================================

def launch_setup(context, *args, **kwargs):
    # context คือ "สภาพแวดล้อม ณ เวลา launch"
    # เก็บค่าของ argument ทั้งหมดที่ผู้ใช้ส่งมา
    # ต้องรับ context เป็น argument แรกเสมอเมื่อใช้กับ OpaqueFunction

    # FindPackageShare ใช้ใน OpaqueFunction ต้องไม่ต่อท้าย .perform(context)
    # เพราะจะถูกใช้เป็น substitution object ใน PathJoinSubstitution
    pkg_share = FindPackageShare('lulugang_description')
    # pkg_share ตอนนี้ยังเป็น object ไม่ใช่ string
    # PathJoinSubstitution จะ resolve ให้เองตอนใช้งาน

    # สร้าง path ไปยังไฟล์ URDF ของเรา
    # PathJoinSubstitution ต่อ path เหมือน os.path.join
    # [pkg_share, 'urdf/robots', 'lulugang.urdf.xacro']
    # → .../share/lulugang_description/urdf/robots/lulugang.urdf.xacro
    urdf_path = PathJoinSubstitution(
        [pkg_share, 'urdf/robots', 'lulugang.urdf.xacro']
    )

    # สร้าง path ไปยังไฟล์ config ของ rviz2
    # → .../share/lulugang_description/rviz/description.rviz
    rviz_config_path = PathJoinSubstitution(
        [pkg_share, 'rviz', 'description.rviz']
    )

    # return list ของ Node ที่จะรัน
    # OpaqueFunction ต้อง return list เสมอ (แม้จะมีแค่ตัวเดียว)
    return [

        # -----------------------------------------------------------
        # Node ที่ 1: joint_state_publisher
        # หน้าที่: publish ค่าของ joint (มุมหมุนของล้อ) ออก topic /joint_states
        # ทำให้ rviz แสดงล้อหมุนได้ ใช้ตอนดู URDF เท่านั้น
        # ตอนใช้หุ่นยนต์จริง firmware จะส่งค่านี้มาเองผ่าน micro-ROS
        # -----------------------------------------------------------
        Node(
            package='joint_state_publisher',    # ชื่อ ROS2 package
            executable='joint_state_publisher', # ชื่อโปรแกรมใน package นั้น
            name='joint_state_publisher',       # ชื่อที่เราตั้งให้ node นี้ใน ROS2

            # condition = เงื่อนไขว่าจะรัน node นี้ไหม
            # IfCondition รับค่า 'true'/'false'
            # LaunchConfiguration('publish_joints') ดึงค่าของ argument 'publish_joints'
            # ถ้าผู้ใช้ส่ง publish_joints:=false → node นี้จะไม่รัน
            condition=IfCondition(LaunchConfiguration('publish_joints')),
        ),

        # -----------------------------------------------------------
        # Node ที่ 2: robot_state_publisher
        # หน้าที่: อ่าน URDF แล้ว publish TF (transform) ให้ทุก node รู้
        #          ว่าชิ้นส่วนแต่ละอันอยู่ตรงไหนในอวกาศ
        # นี่คือ node สำคัญที่สุด ทุกอย่างต้องรู้ตำแหน่งของชิ้นส่วน
        # -----------------------------------------------------------
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',  # แสดง log ออก terminal ที่เรารัน launch

            # parameters คือการตั้งค่าให้ node
            # ส่งเป็น list ของ dict
            parameters=[{
                # 'robot_description' คือชื่อ parameter ที่ robot_state_publisher ต้องการ
                # ค่าของมันคือ URDF ทั้งหมดในรูป string XML

                'robot_description': ParameterValue(
                    # Command(['xacro ', urdf_path]) รันคำสั่ง:
                    #   xacro /path/to/lulugang.urdf.xacro
                    # แล้วเอา output (ซึ่งเป็น URDF XML) มาใส่
                    # xacro คือโปรแกรมที่แปลง .xacro → .urdf
                    Command(['xacro ', urdf_path]),

                    # value_type=str บอก ROS2 ว่า robot_description เป็น string
                    # ถ้าไม่ใส่ ROS2 อาจเดาชนิดข้อมูลผิด
                    value_type=str
                )
            }]
        ),

        # -----------------------------------------------------------
        # Node ที่ 3: rviz2
        # หน้าที่: เปิดโปรแกรม 3D visualization
        #          แสดงโมเดลหุ่นยนต์, TF, LiDAR scan ฯลฯ
        # -----------------------------------------------------------
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',

            # arguments ส่งค่าให้โปรแกรมโดยตรง
            # เหมือนพิมพ์ใน terminal: rviz2 -d /path/to/description.rviz
            # -d คือ flag ของ rviz2 บอกว่าโหลด config ไฟล์ไหน
            arguments=['-d', rviz_config_path],

            # รัน rviz2 ก็ต่อเมื่อ argument 'rviz' เป็น 'true'
            # ใช้: ros2 launch ... description.launch.py rviz:=true
            condition=IfCondition(LaunchConfiguration('rviz')),
        ),
    ]
    # จบ return ของ launch_setup


# ===================================================================
# generate_launch_description — ฟังก์ชันหลักที่ ROS2 เรียกอัตโนมัติ
# ทุก launch file ต้องมีฟังก์ชันนี้ ชื่อห้ามเปลี่ยน
# ===================================================================

def generate_launch_description():
    return LaunchDescription([
        # LaunchDescription รับ list ของ "สิ่งที่จะทำ"
        # ทำงานตามลำดับจากบนลงล่าง

        # ประกาศตัวแปรที่รับจาก command line
        # ผู้ใช้ส่งค่าด้วย: ros2 launch ... ชื่อตัวแปร:=ค่า

        DeclareLaunchArgument(
            name='publish_joints',   # ชื่อตัวแปร (ใช้ใน command line)
            default_value='true',    # ค่า default ถ้าผู้ใช้ไม่ส่งมา
            # → รัน joint_state_publisher ด้วยเสมอ ยกเว้นจะส่ง publish_joints:=false
        ),

        DeclareLaunchArgument(
            name='rviz',
            default_value='false',
            # → ไม่เปิด rviz2 โดย default
            # ถ้าอยากเปิดใช้: ros2 launch ... description.launch.py rviz:=true
        ),

        DeclareLaunchArgument(
            name='use_sim_time',
            default_value='false',
            # → ใช้เวลาจริง (real time)
            # ถ้าทดสอบใน Gazebo simulator ให้ส่ง use_sim_time:=true
        ),

        # OpaqueFunction บอก launch system ว่า
        # "ให้รัน Python function ชื่อ launch_setup ตอน launch time"
        # launch_setup จะ return list ของ Node ที่จะรัน
        OpaqueFunction(function=launch_setup),
    ])