# lulu_robot — คู่มือเปิดโค้ด แก้ไข และรัน

workspace ทดสอบตัวใหม่ของหุ่น LULU (Raspberry Pi 5) **ทุกอย่างรันบน Pi**: micro-ROS (ESP32), LiDAR, EKF, SLAM และ Nav2
คอมใช้แค่ RViz ดูภาพกับกดเป้าหมาย ถ้า WiFi หลุด หุ่นก็ยังทำงานต่อได้

> `~/lulugang` ตัวเดิมยังอยู่ ไม่ได้แก้ ถ้าจะใช้ตัวเดิมก็ยังรันได้เหมือนเดิม

---

## 1. โครงสร้างไฟล์

```
~/lulu_ws/                       ← workspace (บน Pi)
├── src/
│   ├── lulu_robot/              ← แพ็กเกจหลัก (แก้ที่นี่)
│   │   ├── launch/robot.launch.py     ← ตัวเปิดทุกอย่าง
│   │   ├── config/ekf.yaml            ← EKF (รวมล้อ + IMU)
│   │   ├── config/slam.yaml           ← slam_toolbox
│   │   ├── config/nav2_mecanum.yaml   ← Nav2 แบบแมคคานัม (ค่า default ที่ใช้อยู่)
│   │   ├── config/nav2_params.yaml    ← Nav2 ค่าเดิมของ lulugang (สำรอง)
│   │   ├── maps/mymap.yaml/.pgm       ← แผนที่ตั้งต้น
│   │   ├── scripts/health_check.sh    ← สคริปต์ตรวจสุขภาพหุ่น
│   │   ├── CMakeLists.txt / package.xml
│   │   └── README.md                  ← ไฟล์นี้
│   └── lulugang_description/    ← URDF/รูปทรงหุ่น (สำเนาจาก ~/lulugang)
├── build/  install/  log/       ← colcon สร้างเอง ห้ามแก้ในนี้
```

**กฎสำคัญ:** แก้ไฟล์ใน `src/` เท่านั้น แล้ว **build ใหม่ทุกครั้ง** เพราะ `install/` เป็นสำเนา ไม่ได้เป็นลิงก์ (ถ้าแก้ไฟล์ใน `install/` ตรง ๆ build ครั้งต่อไปจะทับหาย)

---

## 2. เปิดโค้ด (เลือก 1 วิธี)

### วิธี A — VS Code บนคอม แก้ไฟล์บน Pi (แนะนำ)
1. ติดตั้ง VS Code บนคอม → Extensions → ค้นหา **Remote - SSH** → Install
2. กด `F1` → พิมพ์ `Remote-SSH: Connect to Host...` → ใส่ `banhros@172.20.10.9`
3. เปิดแล้ว → File → Open Folder → `/home/banhros/lulu_ws/src/lulu_robot`
4. แก้ไฟล์แล้วกด `Ctrl+S` ได้เลย ไฟล์ถูกเซฟลง Pi โดยตรง
5. เปิด terminal ใน VS Code (`` Ctrl+` ``) จะเป็น terminal ของ Pi ใช้ build/รันได้เลย

### วิธี B — nano ผ่าน ssh
```bash
ssh banhros@172.20.10.9
nano ~/lulu_ws/src/lulu_robot/config/ekf.yaml
```
`Ctrl+O` แล้ว `Enter` เพื่อเซฟ · `Ctrl+X` เพื่อออก · `Ctrl+W` เพื่อค้นหา

### วิธี C — ดูอย่างเดียว
```bash
cat ~/lulu_ws/src/lulu_robot/config/ekf.yaml
```

---

## 3. Build หลังแก้ไข

```bash
cd ~/lulu_ws
source /opt/ros/jazzy/setup.bash
colcon build --packages-select lulu_robot          # แก้ไฟล์ใน lulu_robot
colcon build --packages-select lulugang_description  # แก้ URDF
source install/setup.bash
```
แล้ว **Ctrl+C ตัวที่รันอยู่ แล้วรันใหม่** ค่าใหม่จึงจะมีผล

ถ้าอยากเลิก build ทุกครั้ง ให้ build แบบลิงก์ครั้งเดียว (หลังจากนั้นแก้ `.yaml`/`.py` แล้วแค่รันใหม่):
```bash
colcon build --symlink-install
```

---

## 4. รันหุ่น (บน Pi)

```bash
source ~/lulu_ws/install/setup.bash
```

| โหมด | คำสั่ง |
|---|---|
| สร้างแผนที่ (SLAM) | `ros2 launch lulu_robot robot.launch.py` |
| สร้างแผนที่ + นำทาง | `ros2 launch lulu_robot robot.launch.py nav:=true` |
| นำทางบนแผนที่ที่เซฟไว้ | `ros2 launch lulu_robot robot.launch.py slam:=false nav:=true map:=$HOME/maps/room1.yaml` |
| ฐานหุ่นอย่างเดียว | `ros2 launch lulu_robot robot.launch.py slam:=false` |

- รันได้ทีละโหมด เพราะพอร์ต ESP32 กับ LiDAR เปิดได้ทีละตัว สลับโหมดต้อง Ctrl+C ตัวเดิมก่อน
- ดู argument ทั้งหมด: `ros2 launch lulu_robot robot.launch.py --show-args`

**บนคอม (ดูอย่างเดียว):**
```bash
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=0
rviz2 -d ~/lulugang/install/lulugang_navigation/share/lulugang_navigation/rviz/nav.rviz
ros2 run teleop_twist_keyboard teleop_twist_keyboard     # ขับด้วยคีย์บอร์ด
```
⚠️ **ห้ามรัน `slam.launch.py` หรือ `navigation.launch.py` บนคอมพร้อมกับตัวบน Pi** เพราะจะมี SLAM/Nav2 สองชุดแย่งกัน

**เซฟแผนที่ (บน Pi):**
```bash
mkdir -p ~/maps
ros2 run nav2_map_server map_saver_cli -f ~/maps/room1
```

**ตรวจสุขภาพ:**
```bash
ros2 run lulu_robot health_check.sh
```

---

## 5. แต่ละไฟล์แก้อะไรได้บ้าง

### 5.1 `launch/robot.launch.py` — ตัวเปิดทุกอย่าง
เปิด node ตามลำดับ: micro-ROS → URDF → LiDAR → EKF → SLAM → Nav2

| อยากแก้ | ตรงไหน |
|---|---|
| พอร์ต ESP32 / LiDAR | `DeclareLaunchArgument('base_port', ...)` / `('lidar_port', ...)` หรือส่งตอนรัน `base_port:=/dev/ttyUSB0` |
| baudrate ESP32 | `'--baudrate', '921600'` (ต้องตรงกับ firmware) |
| โหมด LiDAR | `'scan_mode': 'Sensitivity'` (A1 มี `Standard` กับ `Sensitivity`) |
| ปิด auto-restart | `respawn=True` → `False` |
| เวลารอก่อนเปิดใหม่ | `respawn_delay=2.0` (วินาที) |
| ค่าตั้งต้นของ slam/nav | `DeclareLaunchArgument('slam', default_value='true')` |
| ไฟล์ Nav2 ที่ใช้ | `DeclareLaunchArgument('nav_params', ...)` หรือส่งตอนรัน `nav_params:=/path/file.yaml` |

### 5.2 `config/ekf.yaml` — รวมข้อมูลล้อ + IMU เป็น `/odom`

| ค่า | ตอนนี้ | ความหมาย |
|---|---|---|
| `frequency` | 50 | รอบคำนวณต่อวินาที (ข้อมูลเข้ามา ~41 Hz ตั้งสูงกว่านี้ไม่ได้อะไรเพิ่ม) |
| `predict_to_current_time` | false | true = ส่ง `/odom` ทุกรอบแม้ไม่มีข้อมูลใหม่ (ทำให้ WiFi หนัก) |
| `odom0_config` | vx, vy, vyaw | ค่าที่ใช้จากล้อ |
| `imu0_config` | vyaw | ค่าที่ใช้จาก IMU |
| `process_noise_covariance` | ค่า default | ดูด้านล่าง |

**ลำดับ 15 ช่องของ `*_config` และ `process_noise_covariance`:**
```
x  y  z  roll pitch yaw  vx vy vz  vroll vpitch vyaw  ax ay az
```
`two_d_mode: true` → ช่องที่มีผลจริงคือ **x y yaw vx vy vyaw**

**ปรับ `process_noise_covariance`:**
- ค่ามากขึ้น → เชื่อเซนเซอร์มาก ตอบสนองไว แต่ `/odom` สั่น
- ค่าน้อยลง → `/odom` นิ่ง แต่หน่วงตอนเริ่มวิ่ง/หยุด/หมุน
- ลองทีละตัว เช่น vyaw `0.02` → `0.1` แล้วดูผล

**ลองใช้ตำแหน่ง x, y จากล้อด้วย (แบบเดิม):** เปลี่ยนแถวแรกของ `odom0_config` เป็น `[true, true, false,`

### 5.3 `config/slam.yaml` — สร้างแผนที่

| ค่า | ตอนนี้ | ความหมาย |
|---|---|---|
| `mode` | mapping | `localization` = ใช้แผนที่เดิม ไม่สร้างใหม่ |
| `resolution` | 0.05 | ขนาดช่องแผนที่ (m) ยิ่งเล็กยิ่งละเอียดแต่หนักขึ้น |
| `map_update_interval` | 2.0 | อัปเดตภาพแผนที่ทุกกี่วินาที |
| `minimum_travel_distance` | 0.2 | ต้องวิ่งกี่เมตรถึงเพิ่ม scan ใหม่ |
| `minimum_travel_heading` | 0.2 | ต้องหมุนกี่ rad ถึงเพิ่ม scan ใหม่ |
| `max_laser_range` | 12.0 | ระยะ LiDAR ที่ใช้ (A1 = 12 m) |
| `do_loop_closing` | true | ปิดวงเมื่อวนกลับมาจุดเดิม |

แผนที่บิด/ซ้อน → ขับช้าลง, หมุนช้าลง, ลด `minimum_travel_*`

### 5.4 `config/nav2_mecanum.yaml` — การนำทางแบบแมคคานัม (ค่า default)
หุ่นแมคคานัมเดินหน้า ถอย สไลด์ข้าง และหมุนได้พร้อมกัน ไฟล์นี้จึงแก้จาก `nav2_params.yaml` ตรงที่มีป้าย `[MECANUM]`:

| ส่วน | ค่า | ผล |
|---|---|---|
| AMCL `robot_model_type` | `OmniMotionModel` (เดิม Differential) | ตอนสไลด์ข้าง AMCL จะประมาณตำแหน่งถูก |
| MPPI `motion_model` | `Omni` | สุ่มทางเลือกทั้ง vx, vy, wz |
| MPPI critics | ลบ `PreferForwardCritic` | ไม่บังคับให้ต้องหันหน้าไปทางที่จะไป |
| `PathAngleCritic.mode` | `1` (เดิม 0) | ไม่สนทิศหน้าหุ่น สไลด์ตามทางได้ |
| เพิ่ม `TwirlingCritic` | weight 10 | ไม่หมุนตัวโดยไม่จำเป็น ใช้การสไลด์แทน |
| `vy_max` / `vy_std` | 0.25 / 0.2 | ความเร็วและการสุ่มแนวข้างเท่ากับแนวหน้า |
| velocity_smoother | `[vx, vy, wz]` = `[0.25, 0.25, 2.0]` | จำกัดความเร็วแนวข้างด้วย |

**ปรับพฤติกรรม:**
- อยากให้หันหน้าตามทางมากขึ้น (เช่นให้กล้องหน้าเห็นทาง) → `PathAngleCritic.mode: 0` หรือใส่ `PreferForwardCritic` กลับเข้า `critics`
- หุ่นยังชอบหมุนตัวระหว่างทาง → เพิ่ม `twirling_cost_weight` (10 → 20)
- สไลด์ข้างเร็ว/ช้าไป → `vy_max` (MPPI) และช่องที่ 2 ของ `max_velocity`/`min_velocity` (velocity_smoother)

**สลับกลับไปใช้ค่าเดิม:**
```bash
ros2 launch lulu_robot robot.launch.py nav:=true nav_params:=$(ros2 pkg prefix lulu_robot)/share/lulu_robot/config/nav2_params.yaml
```

**ขับเองแบบแมคคานัมด้วย teleop:** กด `Shift` ค้างไว้ แล้วกด `U I O J K L M , .` จะสไลด์ข้างได้ (โหมด holonomic)

### 5.4.1 ค่าที่ใช้ร่วมกันในทั้งสองไฟล์ Nav2

| อยากแก้ | หาคำนี้ (`Ctrl+W` ใน nano) |
|---|---|
| ความเร็วสูงสุด | `vx_max`, `vy_max`, `wz_max` (ใน `FollowPath`) |
| ความถี่ควบคุม | `controller_frequency` (ตอนนี้ 10, ถ้า CPU ไหวลอง 20) |
| ขนาดหุ่น | `robot_radius` (มี 2 ที่: local_costmap และ global_costmap) |
| ระยะห่างสิ่งกีดขวาง | `inflation_radius` (2 ที่) |
| ถือว่าถึงเป้าเมื่อห่างกี่ m | `xy_goal_tolerance` |
| ทนต่อ TF ช้า | `transform_tolerance` |

ถ้าแก้ `controller_frequency` ให้แก้ `model_dt` ของ MPPI ให้เท่ากับ `1/controller_frequency` ด้วย (10 Hz → 0.1, 20 Hz → 0.05)

### 5.5 `maps/` — แผนที่ตั้งต้น
ใช้ตอนรัน `slam:=false nav:=true` แล้วไม่ใส่ `map:=` ถ้าอยากเปลี่ยนเป็นแผนที่ใหม่ ให้คัดลอก `room1.yaml` และ `room1.pgm` มาไว้ที่นี่ แล้วแก้ default ของ `map` ใน `robot.launch.py`

### 5.6 `scripts/health_check.sh` — ตรวจสุขภาพ
แก้เกณฑ์ขั้นต่ำได้ที่บรรทัด `chk /odom/unfiltered 30` (เลขท้าย = Hz ขั้นต่ำ)

### 5.7 `lulugang_description/` — รูปทรงหุ่น
- `urdf/robots/lulugang.urdf.xacro` — ตำแหน่ง LiDAR, IMU, ขนาดตัว
- ถ้าย้ายตำแหน่ง LiDAR บนหุ่น ต้องแก้ตรงนี้ ไม่งั้นแผนที่จะเบี้ยว

### 5.8 พอร์ต USB (udev, ต้องใช้ sudo)
- `/etc/udev/rules.d/80-esp32.rules` → `KERNELS=="4-1"` = ช่อง USB ของ ESP32
- `/etc/udev/rules.d/80-lidar.rules` → `KERNELS=="2-1"` = ช่อง USB ของ LiDAR
- ชิป CP2102 ทั้งสองตัวมี serial เดียวกัน จึงต้องผูกชื่อกับ**ช่อง USB** → **อย่าสลับสาย**
- ถ้าสลับไปแล้ว ให้สลับเลข `KERNELS` ในสองไฟล์ แล้วรัน
  ```bash
  sudo udevadm control --reload-rules && sudo udevadm trigger
  ls -l /dev/tty_esp32 /dev/tty_lidar
  ```

---

## 6. แก้ปัญหาที่เจอบ่อย

| อาการ | สาเหตุ / วิธีแก้ |
|---|---|
| LiDAR ขึ้น `SL_RESULT_OPERATION_TIMEOUT` | พอร์ตสลับ → ดูข้อ 5.8 |
| micro-ROS ไม่เชื่อม ESP32 | กดปุ่ม EN/RESET บน ESP32, เช็คไฟ 12 V |
| คอมไม่เห็น topic / RViz ค้าง | WiFi หลุด (hotspot มือถือ) — หุ่นบน Pi ยังทำงานต่อ รอให้กลับมา หรือใช้เราเตอร์จริง |
| `health_check` ขึ้นแดงเรื่อง TF ตอนเพิ่งเปิด | รอ 5–10 วินาทีให้ทุก node พร้อม แล้วรันใหม่ |
| แก้ค่าแล้วไม่มีผล | ลืม build หรือลืมรันใหม่ (ข้อ 3) |
| `cp210x ... failed set request` ใน log | ขึ้นตอนเปิด/ปิดพอร์ต ถ้าขึ้นครั้งเดียวไม่เป็นไร ถ้าขึ้นถี่ เปลี่ยนสาย USB |

---

## 7. ย้อนกลับ
- ไฟล์ตัวเดิมทั้งหมดยังอยู่ใน `~/lulugang` → `ros2 launch lulugang_bringup bringup.launch.py`
- backup ของ `~/lulugang`: `~/lulugang/backup/`
- ถ้าแก้ไฟล์ใน `lulu_robot` พังจนจำไม่ได้: สำรองก่อนแก้ทุกครั้ง
  ```bash
  cp config/ekf.yaml config/ekf.yaml.bak-$(date +%F-%H%M)
  ```
