#!/bin/bash

echo "🚀 Updating system..."
sudo apt update -y

echo "🐍 Installing Python..."
sudo apt install python3 python3-pip -y

echo "📦 Installing dependencies..."
pip3 install telethon flask python-telegram-bot colorama pysocks pytz jdatetime

echo "▶️ Starting bot..."
nohup python3 main.py > output.log 2>&1 &

echo "✅ Bot running in background!"
echo "🌐 Dashboard: http://$(curl -s ifconfig.me):5000"