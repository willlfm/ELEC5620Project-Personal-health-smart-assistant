#!/bin/bash
# ============================================================
# setup_openai_key.sh
# 一键配置 OpenAI API Key 到 .env 文件（适用于 macOS / Linux）
# ============================================================

# 1. 进入当前脚本所在目录（项目根目录）
cd "$(dirname "$0")"

echo "--------------------------------------------"
echo "正在为项目配置 OpenAI API Key ..."
echo "--------------------------------------------"

# 2. 检查 .env 文件是否存在
if [ -f ".env" ]; then
  echo "已检测到 .env 文件。"
else
  echo "未检测到 .env 文件，正在创建..."
  touch .env
fi

# 3. 提示用户输入 API Key
read -p "请输入你的 OpenAI API Key（以 sk- 开头）: " OPENAI_KEY

# 4. 删除旧的 Key（如果存在）
# macOS 的 sed 语法需要加空字符串参数 ''，以防报错
sed -i '' '/^OPENAI_API_KEY=/d' .env

# 5. 写入新的 Key 到 .env 文件
echo "OPENAI_API_KEY=$OPENAI_KEY" >> .env

# 6. 输出结果
echo "--------------------------------------------"
echo "OpenAI API Key 已成功写入 .env 文件"
echo "文件位置: $(pwd)/.env"
echo "--------------------------------------------"
grep OPENAI_API_KEY .env
echo "--------------------------------------------"
echo "请在你的 Python 入口文件中添加以下两行代码，使程序自动加载 .env："
echo ""
echo "from dotenv import load_dotenv"
echo "load_dotenv()"
echo ""
echo "--------------------------------------------"
echo "安全提醒：请确保 .env 文件已被列入 .gitignore，切勿上传到 GitHub！"
echo "--------------------------------------------"


