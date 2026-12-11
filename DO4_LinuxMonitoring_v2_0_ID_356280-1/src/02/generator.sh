#!/bin/bash

DATE="$(date +"%d%m%y")"

binom() {
    local n="$1"
    local k="$2"

    if (( k < 0 || k > n )); then
        echo 0
        return
    fi

    if (( k > n - k )); then
        k=$((n - k))
    fi

    local result=1
    local i
    for ((i = 1; i <= k; i++)); do
        result=$((result * (n - k + i) / i))
    done

    echo "$result"
}

build_name_by_index() {
    local letters="$1"
    local pos="$2"
    local extra="$3"
    local index="$4"

    local letters_count=${#letters}
    local remaining_letters=$((letters_count - pos))
    local char="${letters:pos:1}"

    if ((remaining_letters == 1)); then
        local result=""
        local repeat=$((extra + 1))
        local j
        for ((j = 0; j < repeat; j++)); do
            result+="$char"
        done
        echo "$result"
        return
    fi

    local x
    for ((x = extra; x >= 0; x--)); do
        local block
        block=$(binom $((extra - x + remaining_letters - 2)) $((remaining_letters - 2)))

        if ((index < block)); then
            local prefix=""
            local repeat=$((x + 1))
            local j
            for ((j = 0; j < repeat; j++)); do
                prefix+="$char"
            done

            local suffix
            suffix=$(build_name_by_index "$letters" $((pos + 1)) $((extra - x)) "$index")
            echo "${prefix}${suffix}"
            return
        fi

        index=$((index - block))
    done
}

generate_name() {
    local letters="$1"
    local count="$2"
    local min_length="${3:-5}"
    local max_length="${4:-}"

    local letters_count=${#letters}

    if ((min_length < letters_count)); then
        min_length=$letters_count
    fi

    if [[ -n "$max_length" ]] && ((min_length > max_length)); then
        min_length=$max_length
    fi

    local length=$min_length
    local local_count="$count"
    local variants

    while :; do
        variants=$(binom $((length - 1)) $((letters_count - 1)))
        if ((local_count < variants)); then
            break
        fi

        local_count=$((local_count - variants))
        ((length++))

        if [[ -n "$max_length" ]] && ((length > max_length)); then
            length=$max_length
            variants=$(binom $((length - 1)) $((letters_count - 1)))
            local_count=$(( local_count % variants ))
            break
        fi
    done

    local extra=$((length - letters_count))
    build_name_by_index "$letters" 0 "$extra" "$local_count"
}

generate_folder_name() {
    local letters="$1"
    local folder_index="$2"

    local name
    name=$(generate_name "$letters" "$folder_index")
    echo "${name}_${DATE}"
}

generate_file_name() {
    local pattern="$1"
    local name_index="$2"
    local ext_index="$3"
    local name_letters ext_letters

    IFS='.' read -r name_letters ext_letters <<< "$pattern"

    local filename extension
    filename=$(generate_name "$name_letters" "$name_index")
    extension=$(generate_name "$ext_letters" "$ext_index" "${#ext_letters}" 4)

    echo "${filename}_${DATE}.${extension}"
}
