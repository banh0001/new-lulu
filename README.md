# lulu_robot — คู่มือหุ่นยนต์ LULU (ล้อแมคคานัม, Raspberry Pi 5)

workspace สำหรับทดสอบหุ่น LULU ที่ออกแบบให้ **ทุกอย่างรันบน Pi** ได้แก่ ESP32 (micro-ROS), LiDAR, EKF, SLAM และ Nav2
คอมใช้แค่ RViz ดูภาพ กดเป้าหมาย และขับด้วยคีย์บอร์ด ถ้า WiFi หลุด หุ่นก็ยังทำงานต่อได้

> อัปเดตล่าสุด 2026-12-23 (เพิ่ม AMCL เริ่มตำแหน่งอัตโนมัติ) · `~/lulugang` ตัวเดิมยังอยู่ ไม่ได้แก้ ใช้คู่กันได้ (แต่ห้ามรันพร้อมกัน)

## สารบัญ
1. [เริ่มใช้งานเร็ว — รันทีละขั้น](#1-เริ่มใช้งานเร็ว--รันทีละขั้น-ตั้งแต่เปิดเครื่องจนนำทาง)
2. [ภาพรวมระบบ](#2-ภาพรวมระบบ)
3. [โครงสร้างไฟล์](#3-โครงสร้างไฟล์)
4. [เปิดและแก้โค้ด](#4-เปิดและแก้โค้ด)
5. [Build หลังแก้ไข](#5-build-หลังแก้ไข)
6. [ใช้งาน: สร้างแผนที่ → เซฟ → นำทาง](#6-ใช้งาน-สร้างแผนที่--เซฟ--นำทาง)
7. [แต่ละไฟล์แก้อะไรได้บ้าง](#7-แต่ละไฟล์แก้อะไรได้บ้าง)
8. [ตรวจสุขภาพหุ่น](#8-ตรวจสุขภาพหุ่น)
9. [แก้ปัญหาที่เจอบ่อย](#9-แก้ปัญหาที่เจอบ่อย)
10. [ซิงก์ไฟล์คอม ↔ Pi และย้อนกลับ](#10-ซิงก์ไฟล์คอม--pi-และย้อนกลับ)

---

## 1. เริ่มใช้งานเร็ว — รันทีละขั้น ตั้งแต่เปิดเครื่องจนนำทาง

ใช้ **4 terminal**: บน Pi 2 อัน (ssh เข้าไป) + บนคอม 2 อัน

| Terminal | เครื่อง | ใช้ทำอะไร |
|---|---|---|
| **P1** | Pi | รันหุ่น (ค้างไว้ตลอด) |
| **P2** | Pi | เซฟแผนที่ / ตรวจสุขภาพ |
| **C1** | คอม | RViz |
| **C2** | คอม | teleop ขับหุ่น |

**เปิด terminal บน Pi (P1, P2):**
```bash
ssh banhros@172.20.10.9
source ~/lulu_ws/install/setup.bash
```
**เปิด terminal บนคอม (C1, C2):**
```bash
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=0
```

---

### ขั้น A — สร้างแผนที่ (ทำครั้งแรก หรือเมื่อห้องเปลี่ยน)

**A1. วางหุ่น + แปะเทปที่พื้น** ตรงตำแหน่งและทิศที่หุ่นอยู่ → จุดนี้จะเป็น (0, 0) ของแผนที่

**A2. P1 — เปิดหุ่นโหมดสร้างแผนที่**
```bash
ros2 launch lulu_robot robot.launch.py
```

**A3. P2 — ตรวจว่าพร้อม** (รอ ~10 วินาทีหลัง A2)
```bash
ros2 run lulu_robot health_check.sh
```
ต้องเขียว ✔ ครบ (ถ้าแดง ดู [ข้อ 9](#9-แก้ปัญหาที่เจอบ่อย))

**A4. C1 — เปิด RViz**
```bash
rviz2 -d ~/lulugang/install/lulugang_navigation/share/lulugang_navigation/rviz/nav.rviz
```
Fixed Frame = `map` · ถ้าแผนที่ไม่ขึ้น: Map → Topic → Durability Policy = **Transient Local**

**A5. C2 — ขับหุ่น**
```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```
ขับ **ช้า ๆ** ให้ทั่วห้อง หมุนช้า ๆ แล้ว **วนกลับมาจุดเริ่ม** (ปุ่มดู [6.4](#64-ขับเองด้วย-teleop))

**A6. P2 — เซฟแผนที่ ⚠️ ทำก่อนกด Ctrl+C ที่ P1 ไม่งั้นแผนที่หาย**
```bash
ros2 run lulu_robot save_map.sh room1
```
ต้องขึ้น `Map saved successfully` และ `ok` → ได้ `~/maps/room1.yaml/.pgm/.posegraph/.data`

**A7. (แนะนำ) C2 — สำรองแผนที่มาไว้บนคอม** (กด Ctrl+C teleop ก่อน หรือเปิด terminal ใหม่)
```bash
rsync -a banhros@172.20.10.9:maps ~/lulu_ws/
```

**A8. P1 — Ctrl+C** ปิดโหมดสร้างแผนที่

---

### ขั้น B — นำทางบนแผนที่ที่เซฟไว้

**B1. วางหุ่นกลับบนเทป** (จุดเริ่มทำแผนที่ หันทิศเดิม)

**B2. P1 — เปิดหุ่นโหมดนำทาง**
```bash
ros2 launch lulu_robot robot.launch.py slam:=false nav:=true map:=$HOME/maps/room1.yaml
```
รอ ~15 วินาที จนขึ้น `Managed nodes are active` **2 ครั้ง**

**B3. P2 — ตรวจว่า Nav2 พร้อม**
```bash
for n in amcl map_server controller_server planner_server bt_navigator; do echo "$n: $(ros2 lifecycle get /$n)"; done
```
ทุกตัวต้อง `active [3]` (ถ้าไม่ → Ctrl+C ที่ P1 แล้วรัน B2 ใหม่)

**B4. C1 — RViz** (เปิดค้างไว้จากขั้น A ได้เลย)
- ดูว่า scan (แดง) ทับกำแพงบนแผนที่พอดี
- ไม่พอดี → กด **2D Pose Estimate** คลิกตำแหน่งจริงของหุ่น แล้วลากไปทางที่หุ่นหัน

**B5. C1 — ส่งเป้าหมาย:** กด **2D Goal Pose** → คลิกเป้า แล้วลากกำหนดทิศ → หุ่นวิ่งไปเอง

**B6. หยุด:** หยุดฉุกเฉินกด `k` ใน C2 (teleop) · เลิกใช้กด Ctrl+C ที่ P1

---

### สรุปคำสั่งทั้งหมด (ก๊อปไปใช้)
```bash
# Pi
ros2 launch lulu_robot robot.launch.py                                                    # สร้างแผนที่
ros2 run lulu_robot save_map.sh room1                                                     # เซฟแผนที่ (ขณะ SLAM รัน)
ros2 launch lulu_robot robot.launch.py slam:=false nav:=true map:=$HOME/maps/room1.yaml    # นำทาง
ros2 launch lulu_robot robot.launch.py nav:=true                                          # สร้างแผนที่ + นำทางพร้อมกัน
ros2 run lulu_robot health_check.sh                                                       # ตรวจสุขภาพ
ls ~/maps                                                                                 # ดูแผนที่ที่มี

# คอม
rviz2 -d ~/lulugang/install/lulugang_navigation/share/lulugang_navigation/rviz/nav.rviz
ros2 run teleop_twist_keyboard teleop_twist_keyboard
rsync -a banhros@172.20.10.9:maps ~/lulu_ws/                                              # สำรองแผนที่
```

⚠️ รันบน Pi ได้ **ทีละโหมด** · ห้ามรัน `slam.launch.py` / `navigation.launch.py` / `bringup.launch.py` ของ lulugang พร้อมกัน

---

## 2. ภาพรวมระบบ

```
              ┌──────────────── Raspberry Pi 5 (banhros@172.20.10.9) ────────────────┐
 ESP32 ──USB──┤ micro_ros_agent ─► /odom/unfiltered, /imu/data ─┐                       │
 (ล้อ+IMU)    │                                                  ├─► EKF ─► /odom, TF odom→base_footprint
 RPLidar A1 ──┤ sllidar_node ─► /scan ───────────┬───────────────┘                       │
              │ robot_state_publisher ─► TF base_footprint→laser                          │
              │                                  ├─► slam_toolbox ─► /map, TF map→odom   │
              │                                  └─► Nav2 (MPPI Omni) ─► /cmd_vel ─► ESP32│
              └───────────────────────────────────────────────────────────────────────────┘
                                     ▲ WiFi (ROS_DOMAIN_ID=0)
                          คอม: RViz + teleop เท่านั้น
```

| ส่วน | ความถี่ปกติ | auto-restart |
|---|---|---|
| ล้อ `/odom/unfiltered` | ~35–41 Hz | ✔ (micro-ROS) |
| IMU `/imu/data` | ~41 Hz | ✔ (micro-ROS) |
| EKF `/odom` | ~41 Hz | ✔ |
| LiDAR `/scan` | ~7 Hz | ✔ |

**ทำไมรันทุกอย่างบน Pi:** WiFi (hotspot มือถือ) เคยหลุดเป็นช่วง ๆ (ping 1.7 วินาที หาย 47%) ถ้า SLAM/Nav2 อยู่บนคอม แผนที่จะเสีย และหุ่นจะได้ `/cmd_vel` ช้าหรือค้าง

---

## 3. โครงสร้างไฟล์

```
~/lulu_ws/                           (มีทั้งบน Pi และสำเนาบนคอม)
├── src/
│   ├── lulu_robot/                  ← แพ็กเกจหลัก — แก้ที่นี่
│   │   ├── launch/robot.launch.py       ตัวเปิดทุกอย่าง
│   │   ├── config/ekf.yaml              EKF รวมล้อ + IMU
│   │   ├── config/slam.yaml             slam_toolbox
│   │   ├── config/nav2_mecanum.yaml     Nav2 แบบแมคคานัม (default)
│   │   ├── config/nav2_params.yaml      Nav2 ค่าเดิมของ lulugang (สำรอง)
│   │   ├── maps/mymap.yaml/.pgm         แผนที่ตั้งต้น
│   │   ├── scripts/health_check.sh      ตรวจสุขภาพหุ่น
│   │   ├── scripts/save_map.sh          เซฟแผนที่
│   │   ├── CMakeLists.txt, package.xml
│   │   └── README.md                    ไฟล์นี้
│   └── lulugang_description/        ← URDF + meshes (สำเนาจาก ~/lulugang)
├── maps/                            ← (บนคอม) สำเนาแผนที่ที่ดึงมาจาก Pi
├── build/ install/ log/             ← colcon สร้างเอง (เฉพาะบน Pi) ห้ามแก้

~/maps/                              ← (บน Pi) แผนที่ที่เซฟ เช่น room1.*
```

**กฎ:** แก้ไฟล์ใน `src/` เท่านั้น แล้ว build ใหม่ทุกครั้ง (`install/` เป็นสำเนา ไม่ใช่ลิงก์)

---

## 4. เปิดและแก้โค้ด

### วิธี A — VS Code + Remote-SSH (แนะนำ)
1. VS Code บนคอม → Extensions → ติดตั้ง **Remote - SSH**
2. `F1` → `Remote-SSH: Connect to Host...` → `banhros@172.20.10.9`
3. File → Open Folder → `/home/banhros/lulu_ws/src/lulu_robot`
4. แก้แล้ว `Ctrl+S` = เซฟลง Pi โดยตรง · `` Ctrl+` `` = terminal ของ Pi
5. ดู README แบบจัดรูป: เปิดไฟล์แล้ว `Ctrl+Shift+V`

### วิธี B — nano ผ่าน ssh
```bash
ssh banhros@172.20.10.9
nano ~/lulu_ws/src/lulu_robot/config/ekf.yaml
```
`Ctrl+O` → `Enter` เซฟ · `Ctrl+X` ออก · `Ctrl+W` ค้นหา

### วิธี C — แก้บนคอมแล้วส่งขึ้น Pi
แก้ใน `~/lulu_ws/src/` บนคอม แล้วดู [ข้อ 10](#10-ซิงก์ไฟล์คอม--pi-และย้อนกลับ)

**ก่อนแก้ไฟล์ทุกครั้ง สำรองไว้:**
```bash
cp config/ekf.yaml config/ekf.yaml.bak-$(date +%F-%H%M)
```

---

## 5. Build หลังแก้ไข

```bash
cd ~/lulu_ws
source /opt/ros/jazzy/setup.bash
colcon build --packages-select lulu_robot             # แก้ใน lulu_robot
colcon build --packages-select lulugang_description   # แก้ URDF
source install/setup.bash
```
จากนั้น **Ctrl+C ตัวที่รันอยู่ แล้วรันใหม่** ค่าใหม่ถึงจะมีผล

ไม่อยาก build ทุกครั้งที่แก้ `.yaml`/`.py` → build แบบลิงก์ครั้งเดียว:
```bash
rm -rf build/lulu_robot install/lulu_robot && colcon build --symlink-install
```

---

## 6. ใช้งาน: สร้างแผนที่ → เซฟ → นำทาง

### โหมดทั้งหมด (รันบน Pi ทีละโหมด)
| โหมด | คำสั่ง |
|---|---|
| สร้างแผนที่ | `ros2 launch lulu_robot robot.launch.py` |
| สร้างแผนที่ + นำทางพร้อมกัน | `ros2 launch lulu_robot robot.launch.py nav:=true` |
| นำทางบนแผนที่ที่เซฟ | `ros2 launch lulu_robot robot.launch.py slam:=false nav:=true map:=$HOME/maps/room1.yaml` |
| ฐานหุ่นอย่างเดียว | `ros2 launch lulu_robot robot.launch.py slam:=false` |

สลับโหมด: Ctrl+C ตัวเดิมก่อน (พอร์ต ESP32/LiDAR เปิดได้ทีละตัว)
ดู argument ทั้งหมด: `ros2 launch lulu_robot robot.launch.py --show-args`

⚠️ **ห้ามรัน `slam.launch.py` / `navigation.launch.py` / `bringup.launch.py` ของ lulugang พร้อมกัน** — จะชนกัน

### 6.1 สร้างแผนที่
1. Pi: `ros2 launch lulu_robot robot.launch.py`
2. คอม: เปิด RViz → Fixed Frame = `map` → Add `/map` (Map) และ `/scan` (LaserScan)
   แผนที่ไม่ขึ้น → Map → Topic → Durability Policy = **Transient Local**
3. คอม: ขับด้วย teleop **ช้า ๆ** ให้ทั่วห้อง แล้ววนกลับจุดเริ่ม (loop closure)

### 6.2 เซฟแผนที่ — ทำก่อน Ctrl+C!
```bash
source ~/lulu_ws/install/setup.bash
ros2 run lulu_robot save_map.sh room1        # ไม่ใส่ชื่อ = map_วันที่_เวลา, ไม่เขียนทับไฟล์เดิม
```
| ไฟล์ใน `~/maps/` | ใช้ทำอะไร |
|---|---|
| `room1.yaml` + `room1.pgm` | ให้ Nav2 นำทาง |
| `room1.posegraph` + `room1.data` | ให้ slam_toolbox ทำแผนที่ต่อจากเดิม |

- `.pgm` เปิดเป็นรูปได้: ขาว = ว่าง, ดำ = สิ่งกีดขวาง, เทา = ยังไม่สำรวจ
- ปิดช่องประตูที่ไม่อยากให้หุ่นออก: เปิด `.pgm` ด้วย GIMP ระบายเส้นดำ แล้วเซฟเป็น `.pgm` เดิม
- ดึงมาเก็บบนคอม: `rsync -a banhros@172.20.10.9:maps ~/lulu_ws/`

**แผนที่ที่มีแล้ว:** `room1` (2026-12-23) ขนาด 10.5 × 6.25 m, 0.05 m/ช่อง

### 6.3 นำทาง

**ขั้นตอน (ทุกครั้งที่จะนำทาง)**

1. **วางหุ่นตรงจุดที่เริ่มสร้างแผนที่** หันทิศเดิม (แปะเทปที่พื้นไว้จะง่าย)
2. **บน Pi** — ถ้ามีตัวอื่นรันอยู่ กด Ctrl+C ก่อน แล้ว:
   ```bash
   source ~/lulu_ws/install/setup.bash
   ros2 launch lulu_robot robot.launch.py slam:=false nav:=true map:=$HOME/maps/room1.yaml
   ```
3. **รอ ~15 วินาที** จน terminal ขึ้น `Managed nodes are active` (มี 2 ครั้ง: localization และ navigation)
4. **บนคอม** เปิด RViz (ถ้ายังไม่เปิด) → Fixed Frame = `map`
5. ดูว่า **scan (แดง) ทับกำแพงบนแผนที่พอดี**
   - ไม่พอดี → กด **2D Pose Estimate** คลิกตำแหน่งจริงของหุ่น แล้วลากไปทางที่หุ่นหัน
   - ขยับหุ่นด้วย teleop นิดหน่อย AMCL จะลงตัวเร็วขึ้น
6. กด **2D Goal Pose** → คลิกเป้าหมาย แล้วลากกำหนดทิศ → หุ่นวิ่งไปเอง
7. หยุดฉุกเฉิน: กด `k` ใน teleop หรือ Ctrl+C บน Pi (ยกหุ่นขึ้นถ้าจำเป็น)

**ตำแหน่งเริ่มต้นอัตโนมัติ:** `nav2_mecanum.yaml` ตั้ง AMCL ไว้ที่
```yaml
amcl:
  ros__parameters:
    set_initial_pose: true
    initial_pose: {x: 0.0, y: 0.0, z: 0.0, yaw: 0.0}   # (0,0,0) = จุดเริ่มทำแผนที่
```
ทำให้มี TF `map → odom` ตั้งแต่เปิด → Nav2 เปิดครบเองไม่ค้าง
ถ้าอยากเริ่มที่จุดอื่นประจำ (เช่นแท่นชาร์จ) แก้ `x, y, yaw` ตรงนี้ (ดูพิกัดได้จากการกด **Publish Point** ใน RViz แล้ว `ros2 topic echo /clicked_point`)

**เช็คว่า Nav2 เปิดครบ (บน Pi, terminal ใหม่):**
```bash
source /opt/ros/jazzy/setup.bash
for n in amcl map_server controller_server planner_server bt_navigator; do echo "$n: $(ros2 lifecycle get /$n)"; done
```
ทุกตัวต้องเป็น `active [3]`

**ทดสอบแมคคานัม:** ตั้งเป้าตรง ๆ ด้านข้างหุ่น → หุ่นควร **สไลด์ข้าง** ไปโดยไม่หมุนตัวก่อน

**ใช้แผนที่อื่น:** เปลี่ยน `map:=$HOME/maps/ชื่อ.yaml` (และวางหุ่นที่จุดเริ่มของแผนที่นั้น)

### 6.4 ขับเองด้วย teleop
```
   u    i    o        i/, = เดินหน้า/ถอย   j/l = หมุนซ้าย/ขวา
   j    k    l        k   = หยุด
   m    ,    .        Shift + j/l = สไลด์ซ้าย/ขวา (แมคคานัม)
                      q/z = เพิ่ม/ลดความเร็ว
```

---

## 7. แต่ละไฟล์แก้อะไรได้บ้าง

### 7.1 `launch/robot.launch.py`
ลำดับการเปิด: micro-ROS → URDF → LiDAR → EKF → SLAM → Nav2

| argument | default | ความหมาย |
|---|---|---|
| `base_port` | `/dev/tty_esp32` | พอร์ต ESP32 |
| `lidar_port` | `/dev/tty_lidar` | พอร์ต LiDAR |
| `slam` | `true` | เปิด slam_toolbox |
| `nav` | `false` | เปิด Nav2 |
| `map` | `maps/mymap.yaml` | แผนที่ (ใช้เมื่อ `slam:=false nav:=true`) |
| `nav_params` | `config/nav2_mecanum.yaml` | ไฟล์ Nav2 |

แก้ในโค้ด:
| อยากแก้ | ตรงไหน |
|---|---|
| baudrate ESP32 | `'--baudrate', '921600'` (ต้องตรง firmware) |
| โหมด LiDAR | `'scan_mode': 'Sensitivity'` (หรือ `Standard`) |
| ปิด auto-restart | `respawn=True` → `False` |
| เวลารอก่อนเปิดใหม่ | `respawn_delay=2.0` |

### 7.2 `config/ekf.yaml` — รวมล้อ + IMU เป็น `/odom`

| ค่า | ตอนนี้ | ความหมาย |
|---|---|---|
| `frequency` | 50 | รอบคำนวณ/วินาที (ข้อมูลเข้า ~41 Hz ตั้งสูงกว่านี้ไม่ได้อะไรเพิ่ม) |
| `predict_to_current_time` | false | true = ส่ง `/odom` ทุกรอบแม้ไม่มีข้อมูลใหม่ (WiFi หนัก) |
| `odom0_config` | vx, vy, vyaw | ค่าที่ใช้จากล้อ |
| `imu0_config` | vyaw | ค่าที่ใช้จาก IMU |
| `process_noise_covariance` | ค่า default | ดูด้านล่าง |

ลำดับ 15 ช่องของ `*_config` และ `process_noise_covariance`:
```
x  y  z  roll pitch yaw  vx vy vz  vroll vpitch vyaw  ax ay az
```
`two_d_mode: true` → ช่องที่มีผล: **x y yaw vx vy vyaw**

- `process_noise_covariance` มากขึ้น → เชื่อเซนเซอร์มาก ตอบสนองไว แต่สั่น · น้อยลง → นิ่ง แต่หน่วง
- ลองทีละตัว เช่น vyaw `0.02` → `0.1`
- ใช้ตำแหน่ง x, y จากล้อด้วย (แบบเดิม): แถวแรกของ `odom0_config` → `[true, true, false,`
- ความน่าเชื่อถือของเซนเซอร์มาจาก firmware: IMU vyaw covariance 1e-5, ล้อ 1e-4 → EKF เชื่อ IMU ตอนหมุนมากกว่า
- firmware ตัด gyro ที่ต่ำกว่า ±0.01 rad/s เป็น 0 (กัน noise ตอนจอด) — ปกติ

### 7.3 `config/slam.yaml` — สร้างแผนที่

| ค่า | ตอนนี้ | ความหมาย |
|---|---|---|
| `mode` | mapping | `localization` = ใช้แผนที่เดิม ไม่สร้างใหม่ |
| `resolution` | 0.05 | ขนาดช่อง (m) |
| `map_update_interval` | 2.0 | อัปเดตภาพแผนที่ทุกกี่วินาที |
| `minimum_travel_distance` | 0.2 | วิ่งกี่ m ถึงเพิ่ม scan |
| `minimum_travel_heading` | 0.2 | หมุนกี่ rad ถึงเพิ่ม scan |
| `max_laser_range` | 12.0 | ระยะ LiDAR (A1 = 12 m) |
| `transform_timeout` | 0.5 | รอ TF ได้นานเท่าไร |
| `do_loop_closing` | true | ปิดวงเมื่อกลับจุดเดิม |

แผนที่บิด/กำแพงซ้อน → ขับและหมุนช้าลง, ลด `minimum_travel_*`

### 7.4 `config/nav2_mecanum.yaml` — นำทางแบบแมคคานัม (default)
จุดที่ต่างจากค่าเดิม มีป้าย `[MECANUM]` ในไฟล์:

| ส่วน | ค่า | ผล |
|---|---|---|
| AMCL `robot_model_type` | `OmniMotionModel` (เดิม Differential) | ระบุตำแหน่งถูกตอนสไลด์ข้าง |
| MPPI `motion_model` | `Omni` | วางแผนทั้ง vx, vy, wz |
| MPPI critics | ลบ `PreferForwardCritic` | ไม่บังคับให้หันหน้าก่อนเดิน |
| `PathAngleCritic.mode` | `1` (เดิม 0) | ไม่สนทิศหน้าหุ่น สไลด์ตามทางได้ |
| `TwirlingCritic` | เปิด, weight 10 | ไม่หมุนตัวโดยไม่จำเป็น |

ปรับพฤติกรรม:
- อยากให้หันหน้าตามทาง (กล้องหน้าเห็นทาง) → `PathAngleCritic.mode: 0`
- ยังหมุนตัวบ่อย → `twirling_cost_weight` 10 → 20
- ใช้ค่าเดิม: `nav_params:=$(ros2 pkg prefix lulu_robot)/share/lulu_robot/config/nav2_params.yaml`

ค่าทั่วไป (มีในทั้งสองไฟล์ Nav2) — ค้นด้วย `Ctrl+W` ใน nano:

| อยากแก้ | หาคำนี้ | ตอนนี้ |
|---|---|---|
| ความเร็วสูงสุด | `vx_max`, `vy_max`, `wz_max` + `max_velocity` (velocity_smoother) | 0.25 m/s, 0.25 m/s, 1.9 rad/s |
| ความถี่ควบคุม | `controller_frequency` | 10 Hz |
| ขนาดหุ่น | `robot_radius` (2 ที่) | 0.25 m |
| ระยะห่างสิ่งกีดขวาง | `inflation_radius` (2 ที่) | 0.70 m |
| ถึงเป้าเมื่อห่าง | `xy_goal_tolerance` / `yaw_goal_tolerance` | 0.15 m / 0.25 rad |

แก้ `controller_frequency` ต้องแก้ `model_dt` = 1/ความถี่ ด้วย (10 Hz → 0.1, 20 Hz → 0.05)

### 7.5 `scripts/`
- `health_check.sh` — เกณฑ์ขั้นต่ำแก้ที่ `chk /odom/unfiltered 30` (เลขท้าย = Hz)
- `save_map.sh` — โฟลเดอร์เก็บแผนที่แก้ที่ `DIR=$HOME/maps`

### 7.6 `lulugang_description/urdf/robots/lulugang.urdf.xacro`
ตำแหน่ง LiDAR, IMU, ขนาดตัว — ถ้าย้าย LiDAR บนหุ่นต้องแก้ตรงนี้ ไม่งั้นแผนที่เบี้ยว

### 7.7 พอร์ต USB (udev — ต้องใช้ sudo)
| ไฟล์ | ค่า | ชื่อที่ได้ |
|---|---|---|
| `/etc/udev/rules.d/80-esp32.rules` | `KERNELS=="4-1"` | `/dev/tty_esp32` |
| `/etc/udev/rules.d/80-lidar.rules` | `KERNELS=="2-1"` | `/dev/tty_lidar` |

ชิป CP2102 ทั้งสองตัวมี serial ซ้ำ (`0001`) จึงผูกกับ**ช่อง USB** → **อย่าสลับสาย**
ถ้าสลับแล้ว: สลับเลข `KERNELS` ในสองไฟล์ แล้ว
```bash
sudo udevadm control --reload-rules && sudo udevadm trigger
ls -l /dev/tty_esp32 /dev/tty_lidar
```

### 7.8 Firmware ESP32 (`~/Desktop/LUNA_BOT_CUSTOM` บนคอม)
- ส่งข้อมูลทุก `CONTROL_TIMER 20` ms (ตั้ง 50 Hz, ได้จริง ~41 Hz), baud 921600
- รองรับ `linear.y` (สไลด์ข้าง) แล้ว
- แก้ firmware ต้องแฟลช ESP32 ใหม่ — เก็บ firmware เดิมไว้เสมอ

---

## 8. ตรวจสุขภาพหุ่น

```bash
ros2 run lulu_robot health_check.sh
```
ตรวจ: พอร์ต USB · ความถี่ทุก topic · TF (`odom→base_footprint`, `base_footprint→laser`, `map→odom`) · โหลด CPU / อุณหภูมิ / RAM · log ไฟตก/USB หลุด

- เพิ่งเปิดหุ่น → รอ 10 วินาทีก่อนรัน
- `map odom` ขึ้นแดงในโหมด `slam:=false nav:=false` = ปกติ (ไม่มีแผนที่)

ดู CPU ระหว่างรัน: `top` (กด `1` ดูแยกคอร์, `q` ออก) — Pi 5 ควรมี load < 4

---

## 9. แก้ปัญหาที่เจอบ่อย

| อาการ | สาเหตุ / วิธีแก้ |
|---|---|
| LiDAR `SL_RESULT_OPERATION_TIMEOUT` | พอร์ตสลับ → [ข้อ 7.7](#77-พอร์ต-usb-udev--ต้องใช้-sudo) |
| micro-ROS ไม่เชื่อม ESP32 | กด EN/RESET บน ESP32, เช็คไฟ 12 V, ถอดเสียบ USB ช่องเดิม |
| คอมไม่เห็น topic / RViz ค้าง | WiFi หลุด — หุ่นบน Pi ยังทำงาน รอให้กลับ หรือใช้เราเตอร์จริงแทน hotspot · เช็ค `ROS_DOMAIN_ID=0` ทั้งสองเครื่อง |
| `/map` ไม่ขึ้นใน RViz | Durability = Transient Local · Fixed Frame = `map` |
| หุ่นไม่วิ่งตาม 2D Goal | เช็ค Nav2 active ครบ ([6.3](#63-นำทาง)) · ดู terminal Pi ว่ามี error ไหม · `ros2 topic echo /cmd_vel` |
| Nav2 ขึ้น `Aborting bringup` / `planner_server: inactive` | Nav2 รอ TF `map` ไม่ทันแล้วยกเลิกเอง (ไม่ลองใหม่) → Ctrl+C แล้วรันใหม่ · เช็คว่า `set_initial_pose: true` อยู่ใน `nav2_mecanum.yaml` |
| scan ไม่ทับกำแพง / หุ่นในแผนที่อยู่ผิดที่ | กด 2D Pose Estimate ใหม่ · วางหุ่นที่จุดเริ่มทำแผนที่ |
| หุ่นหมุนวนไม่ถึงเป้า | ลดความเร็ว, เพิ่ม `xy_goal_tolerance`, เพิ่ม `twirling_cost_weight` |
| แผนที่บิด/ซ้อน | ขับช้าลง, หมุนช้าลง, ลองปรับ EKF ([7.2](#72-configekfyaml--รวมล้อ--imu-เป็น-odom)) |
| แก้ค่าแล้วไม่มีผล | ลืม build หรือลืมรันใหม่ ([ข้อ 5](#5-build-หลังแก้ไข)) |
| `cp210x ... failed set request` | ขึ้นตอนเปิด/ปิดพอร์ต ครั้งเดียวไม่เป็นไร ถ้าถี่ให้เปลี่ยนสาย USB |
| สองชุดชนกัน | เช็คว่าไม่มี SLAM/Nav2 บนคอม: `ps aux \| grep -E "slam_toolbox\|controller_server"` |

---

## 10. ซิงก์ไฟล์คอม ↔ Pi และย้อนกลับ

ไฟล์บนคอมเป็น**สำเนา ไม่ซิงก์เอง** — แนะนำแก้บน Pi เป็นหลัก แล้วดึงมาเก็บ

```bash
# Pi → คอม (เก็บ backup โค้ด + แผนที่)
rsync -a banhros@172.20.10.9:lulu_ws/src ~/lulu_ws/
rsync -a banhros@172.20.10.9:maps ~/lulu_ws/

# คอม → Pi (หลังแก้บนคอม) แล้ว build บน Pi ตามข้อ 5
rsync -a ~/lulu_ws/src/ banhros@172.20.10.9:lulu_ws/src/
```

**ย้อนกลับไประบบเดิม:**
- ระบบเดิมทั้งหมดอยู่ที่ `~/lulugang` บน Pi → `ros2 launch lulugang_bringup bringup.launch.py`
- backup ของ `~/lulugang`: `~/lulugang/backup/`
- ข้อมูลทดสอบ EKF (rosbag): `~/ekf_bags/` บน Pi
  ```bash
  cp config/ekf.yaml config/ekf.yaml.bak-$(date +%F-%H%M)
  ```
