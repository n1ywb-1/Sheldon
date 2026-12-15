#!/bin/bash

set -eu

dev=/sys/bus/pci/devices/0000:01:00.0

printf 'date=%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
printf 'uname=%s\n' "$(uname -a)"
printf 'pci='
lspci -s 01:00.0 -nn | head -n 1

for f in vendor device subsystem_vendor subsystem_device revision \
         current_link_speed max_link_speed current_link_width max_link_width \
         power_state power/runtime_status power/control d3cold_allowed; do
    path="$dev/$f"
    if [ -e "$path" ]; then
        printf '%s=' "$(basename "$f")"
        cat "$path" 2>/dev/null || true
    fi
done

printf '\nnouveau_modparams:\n'
for f in /sys/module/nouveau/parameters/*; do
    [ -e "$f" ] || continue
    printf '%s=' "$(basename "$f")"
    cat "$f" 2>/dev/null || true
done

printf '\nrender_devices:\n'
ls -l /dev/dri/renderD128 /dev/dri/renderD129 2>/dev/null || true

printf '\nnouveau_hwmon:\n'
for d in /sys/class/hwmon/hwmon*; do
    [ -e "$d/name" ] || continue
    [ "$(cat "$d/name" 2>/dev/null)" = nouveau ] || continue
    find "$d" -maxdepth 1 -type f -printf '%f=' -exec cat {} \; 2>/dev/null
done

printf '\nopengl_nouveau:\n'
DRI_PRIME=1 glxinfo -B 2>/dev/null |
    grep -E 'Vendor|Device|Version|Video memory|Unified memory|renderer'

printf '\negl_nouveau:\n'
eglinfo -B 2>/dev/null |
    grep -E 'NVD9|OpenGL ES|OpenGL core|Surfaceless|Device platform'

printf '\nkernel_nouveau:\n'
dmesg 2>/dev/null |
    grep -i -A4 -B4 'nouveau' |
    tail -n 160
