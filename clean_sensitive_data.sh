#!/bin/bash
# 清理项目中的敏感信息脚本

echo "开始清理敏感信息..."

# 1. 删除包含真实 API Key 的配置文件
if [ -f "backend/conf/model/siliconflow_deepseek_v3.yaml" ]; then
    echo "删除配置文件: backend/conf/model/siliconflow_deepseek_v3.yaml"
    rm backend/conf/model/siliconflow_deepseek_v3.yaml
fi

# 2. 删除 CLAUDE.md 文件（包含 API Key）
if [ -f "CLAUDE.md" ]; then
    echo "删除文件: CLAUDE.md"
    rm CLAUDE.md
fi

# 3. 检查是否还有其他文件包含 API Key
echo ""
echo "检查是否还有文件包含敏感信息..."
if grep -r "sk-jgjuvxzmfwqgptrtrbdwggbrrkdzcvpqxxikrsmvhlerulcp" . --exclude-dir=.git --exclude="clean_sensitive_data.sh" 2>/dev/null; then
    echo "⚠️  警告：发现上述文件仍包含 API Key，请手动检查并清理"
else
    echo "✅ 未发现包含 API Key 的文件"
fi

echo ""
echo "清理完成！"
echo ""
echo "提交前请确保："
echo "1. 运行 git status 检查文件状态"
echo "2. 确认 .gitignore 已正确配置"
echo "3. 使用 git add -A 添加所有更改"
echo "4. 提交更改: git commit -m 'Remove sensitive data and add deployment guide'"