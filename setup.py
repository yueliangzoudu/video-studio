#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PPT 工作室 - 部署配置工具
在终端运行: python setup.py
"""

import os
import json
import sys

def main():
    print("=" * 50)
    print("  PPT 工作室 - 配置工具")
    print("=" * 50)
    print()

    # 检测系统
    is_windows = sys.platform == 'win32'

    # 1. 检查环境变量
    print("[1/4] 检查环境变量...")
    env_file = '.env.local'
    if os.path.exists(env_file):
        with open(env_file, 'r', encoding='utf-8') as f:
            content = f.read()
        if 'your_supabase_url' in content.lower() or '你的' in content:
            print("  ⚠  .env.local 尚未配置")
            url = input("  请输入 Supabase URL (留空跳过): ").strip()
            key = input("  请输入 Supabase Anon Key (留空跳过): ").strip()
            if url and key:
                with open(env_file, 'w', encoding='utf-8') as f:
                    f.write(f"NEXT_PUBLIC_SUPABASE_URL={url}\n")
                    f.write(f"NEXT_PUBLIC_SUPABASE_ANON_KEY={key}\n")
                print("  ✓ 已保存")
        else:
            print("  ✓ 已配置")
    else:
        print("  ⚠  未找到 .env.local")
        with open(env_file, 'w', encoding='utf-8') as f:
            f.write("NEXT_PUBLIC_SUPABASE_URL=\n")
            f.write("NEXT_PUBLIC_SUPABASE_ANON_KEY=\n")
        print("  ✓ 已创建模板 .env.local")

    # 2. 安装依赖
    print()
    print("[2/4] 安装 Node.js 依赖...")
    if os.system("npm install") == 0:
        print("  ✓ npm install 完成")
    else:
        print("  ✗ 失败，请手动运行 npm install")

    # 3. 构建
    print()
    print("[3/4] 构建项目...")
    if os.system("npm run build") == 0:
        print("  ✓ 构建成功")
    else:
        print("  ✗ 构建失败，请检查代码错误")

    # 4. 生成 Vercel 配置
    print()
    print("[4/4] 生成部署配置...")
    vercel_json = {
        "framework": "nextjs",
        "buildCommand": "next build",
        "outputDirectory": ".next",
        "installCommand": "npm install",
    }
    with open('vercel.json', 'w', encoding='utf-8') as f:
        json.dump(vercel_json, f, indent=2)
    print("  ✓ vercel.json 已就绪")

    print()
    print("=" * 50)
    print("  配置完成!")
    print("=" * 50)
    print()
    print("  部署方式 1: Vercel (推荐)")
    print("    git push 到 GitHub → 在 Vercel 导入即可")
    print()
    print("  部署方式 2: 阿里云服务器")
    print("    npm run start  # 前端 (端口 3000)")
    print("    python bridge/桥接服务器v3.py  # AI桥接")
    print()
    print("  环境变量 (需在 Vercel 添加):")
    print("    NEXT_PUBLIC_SUPABASE_URL")
    print("    NEXT_PUBLIC_SUPABASE_ANON_KEY")
    print()

if __name__ == '__main__':
    main()
