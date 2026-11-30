#!/usr/bin/env bash
set -u
echo '=== Interfaces ==='
ip -br addr
echo '=== Routes ==='
ip route
echo '=== Route to client namespace ==='
ip route get 192.168.56.10
echo '=== Server port ==='
ss -lntp | grep ':5000' || true
