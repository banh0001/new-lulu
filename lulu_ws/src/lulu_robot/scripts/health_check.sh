#!/usr/bin/env bash
# ตรวจสุขภาพหุ่น: ./health_check.sh  (หรือ ros2 run lulu_robot health_check.sh)
source /opt/ros/jazzy/setup.bash >/dev/null 2>&1
ok(){ printf "  \e[32m✔\e[0m %s\n" "$*"; }; bad(){ printf "  \e[31m✘\e[0m %s\n" "$*"; }
echo "== อุปกรณ์"
for d in tty_esp32 tty_lidar; do [ -e /dev/$d ] && ok "/dev/$d -> $(readlink /dev/$d)" || bad "/dev/$d ไม่มี (สาย USB หลุด/สลับช่อง?)"; done
echo "== ความถี่ topic"
chk(){ r=$(timeout 5 ros2 topic hz "$1" 2>/dev/null | grep -m1 average | awk '{print $3}')
  if [ -z "$r" ]; then bad "$1 ไม่มีข้อมูล"; elif awk "BEGIN{exit !($r>=$2)}"; then ok "$1 ${r} Hz"; else bad "$1 ${r} Hz (ต่ำกว่า $2)"; fi; }
chk /odom/unfiltered 30; chk /imu/data 30; chk /odom 30; chk /scan 5
echo "== TF"
for p in "odom base_footprint" "base_footprint laser" "map odom"; do
  timeout 10 ros2 run tf2_ros tf2_echo $p 2>&1 | grep -q Translation && ok "$p" || bad "$p ไม่มี"; done
echo "== ระบบ"
ok "load $(cut -d' ' -f1-3 /proc/loadavg) | temp $(awk '{printf "%.1f°C",$1/1000}' /sys/class/thermal/thermal_zone0/temp) | ram ว่าง $(free -h | awk '/Mem/{print $7}')"
t=$(cat /sys/devices/platform/cpu_thermal/../soc/*/throttled 2>/dev/null); [ -n "$t" ] && echo "  throttled=$t"
journalctl -k --since "-30min" --no-pager 2>/dev/null | grep -iE "under-voltage|cp210x.*fail|disconnect" | tail -3
