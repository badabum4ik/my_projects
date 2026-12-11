#!/bin/bash

get_hostname() {
    hostname
}

get_timezone() {
    local tz # локальная переменная для этой ф-ции
    tz=$(timedatectl show --property=Timezone --value 2>/dev/null) # узнает часовой пояс, сообщения об ошибках скидываются в /dev/null
    if [ -z "$tz" ]; then # если строка пустая то
        tz=$(cat /etc/timezone 2>/dev/null || echo "UTC") # альтернативый способ получения часового пояса
    fi
    local utc_offset
    utc_offset=$(date +%:z) # получение даты со смещением типа +3:00
    echo "$tz UTC $utc_offset"
}

get_user() {
    whoami
}

get_os() {
    if [ -f /etc/os-release ]; then
        . /etc/os-release
        echo "$PRETTY_NAME"
    elif command -v lsb_release &>/dev/null; then
        lsb_release -d | cut -f2-
    else
        uname -s -r
    fi
}

get_date() {
    date "+%d %b %Y %H:%M:%S"
}

get_uptime() {
    uptime -p | sed 's/^up //'
}

get_uptime_sec() {
    awk '{print int($1)}' /proc/uptime
}

get_ip() {
    ip -4 addr show scope global | grep -oP '(?<=inet\s)\d+(\.\d+){3}' | head -1
}

get_mask() {
    local cidr
    cidr=$(ip -4 addr show scope global | grep -oP '(?<=inet\s)[^/]+/\K\d+' | head -1)
    if [ -n "$cidr" ]; then
        local bits
        bits=$(printf '%*s' "$cidr" '' | tr ' ' '1')
        bits=$(printf '%-32s' "$bits" | tr ' ' '0')
        local mask_bin1="${bits:0:8}"
        local mask_bin2="${bits:8:8}"
        local mask_bin3="${bits:16:8}"
        local mask_bin4="${bits:24:8}"
        echo "$((2#${mask_bin1}))"."$((2#${mask_bin2}))"."$((2#${mask_bin3}))"."$((2#${mask_bin4}))"
    else
        echo "255.255.255.0"
    fi
}

get_gateway() {
    ip route | awk '/default/ {print $3; exit}'
}

get_ram_total() {
    free -b | awk '/Mem:/ {printf "%.3f GB", $2/1073741824}'
}

get_ram_used() {
    free -b | awk '/Mem:/ {printf "%.3f GB", $3/1073741824}'
}

get_ram_free() {
    free -b | awk '/Mem:/ {printf "%.3f GB", $4/1073741824}'
}

get_space_root_total() {
    df -k / | awk 'NR==2 {printf "%.2f MB", $2/1024}'
}

get_space_root_used() {
    df -k / | awk 'NR==2 {printf "%.2f MB", $3/1024}'
}

get_space_root_free() {
    df -k / | awk 'NR==2 {printf "%.2f MB", $4/1024}'
}