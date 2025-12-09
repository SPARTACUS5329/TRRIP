#!/bin/bash

USERNAME=$(whoami)

run_and_wait() {
    local category=$1
    local benchmark=$2
    local policy=$3
    
    echo "Running: ./trriprunscript $category $benchmark $policy"
    ./trriprunscript $category $benchmark $policy
    
    sleep 2
    
    while pgrep -u $USERNAME -f "$benchmark" > /dev/null; do
        echo "  $benchmark still running... ($(date +%H:%M:%S))"
        sleep 60
    done
    
    echo "Completed: $benchmark"
    echo ""
}

# Test with just 2-3 first!

# Note: "xalan" configuration file needs to be renamed to just "xalan" I think it had a longer name (see line 33 etc).

# run_and_wait "SPEC" "bzip2" "LRU"
# run_and_wait "SPEC" "gcc" "LRU"
# run_and_wait "SPEC" "mcf" "LRU"
# run_and_wait "SPEC" "hmmer" "LRU"
# run_and_wait "SPEC" "libquantum" "LRU"
# run_and_wait "SPEC" "xalan" "LRU"
# run_and_wait "SPEC" "cactusADM" "LRU"
# run_and_wait "SPEC" "namd" "LRU"
# run_and_wait "SPEC" "soplex" "LRU"
# run_and_wait "SPEC" "calculix" "LRU"
# run_and_wait "SPEC" "lbm" "LRU"
# 
# run_and_wait "PARSEC" "blackscholes" "LRU"
# run_and_wait "PARSEC" "bodytrack" "LRU"
# run_and_wait "PARSEC" "canneal" "LRU"
# run_and_wait "PARSEC" "fluidanimate" "LRU"
# run_and_wait "PARSEC" "streamcluster" "LRU"
# run_and_wait "PARSEC" "swaptions" "LRU"
# run_and_wait "PARSEC" "x264" "LRU"
# 
# run_and_wait "SPEC" "bzip2" "LFU"
# run_and_wait "SPEC" "gcc" "LFU"
# run_and_wait "SPEC" "mcf" "LFU"
# run_and_wait "SPEC" "hmmer" "LFU"
# run_and_wait "SPEC" "libquantum" "LFU"
# run_and_wait "SPEC" "xalan" "LFU"
# run_and_wait "SPEC" "cactusADM" "LFU"
# run_and_wait "SPEC" "namd" "LFU"
# run_and_wait "SPEC" "soplex" "LFU"
# run_and_wait "SPEC" "calculix" "LFU"
# run_and_wait "SPEC" "lbm" "LFU"
# 
# run_and_wait "PARSEC" "blackscholes" "LFU"
# run_and_wait "PARSEC" "bodytrack" "LFU"
# run_and_wait "PARSEC" "canneal" "LFU"
# run_and_wait "PARSEC" "fluidanimate" "LFU"
# run_and_wait "PARSEC" "streamcluster" "LFU"
# run_and_wait "PARSEC" "swaptions" "LFU"
# run_and_wait "PARSEC" "x264" "LFU"

run_and_wait "SPEC" "bzip2" "SRRIP"
run_and_wait "SPEC" "gcc" "SRRIP"
run_and_wait "SPEC" "mcf" "SRRIP"
run_and_wait "SPEC" "hmmer" "SRRIP"
run_and_wait "SPEC" "libquantum" "SRRIP"
run_and_wait "SPEC" "xalan" "SRRIP"
run_and_wait "SPEC" "cactusADM" "SRRIP"
run_and_wait "SPEC" "namd" "SRRIP"
run_and_wait "SPEC" "soplex" "SRRIP"
run_and_wait "SPEC" "calculix" "SRRIP"
run_and_wait "SPEC" "lbm" "SRRIP"

run_and_wait "PARSEC" "blackscholes" "SRRIP"
run_and_wait "PARSEC" "bodytrack" "SRRIP"
run_and_wait "PARSEC" "canneal" "SRRIP"
run_and_wait "PARSEC" "fluidanimate" "SRRIP"
run_and_wait "PARSEC" "streamcluster" "SRRIP"
run_and_wait "PARSEC" "swaptions" "SRRIP"
run_and_wait "PARSEC" "x264" "SRRIP"