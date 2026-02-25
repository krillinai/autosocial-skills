@echo off
REM Multi-Platform Publish Skill 安装脚本（Windows）
REM 将 skill 安装到全局 Claude Code skills 目录

setlocal enabledelayedexpansion

set SKILL_NAME=multi-platform-publish
set SOURCE_DIR=.claude\skills\%SKILL_NAME%
set TARGET_DIR=%USERPROFILE%\.claude\skills\%SKILL_NAME%

echo ===================================
echo Multi-Platform Publish Skill 安装
echo ===================================
echo.

REM 检查源目录是否存在
if not exist "%SOURCE_DIR%" (
    echo ❌ 错误: 找不到 skill 源目录: %SOURCE_DIR%
    echo    请确保在项目根目录运行此脚本
    exit /b 1
)

REM 创建目标目录（如果不存在）
if not exist "%USERPROFILE%\.claude\skills" (
    mkdir "%USERPROFILE%\.claude\skills"
)

REM 检查目标目录是否已存在
if exist "%TARGET_DIR%" (
    echo ⚠️  目标目录已存在: %TARGET_DIR%
    set /p REPLY="是否覆盖现有安装？(y/N) "
    if /i not "!REPLY!"=="y" (
        echo ❌ 安装已取消
        exit /b 0
    )
    rmdir /s /q "%TARGET_DIR%"
)

REM 复制 skill 文件
echo 📦 正在复制 skill 文件...
xcopy /E /I /Y "%SOURCE_DIR%" "%TARGET_DIR%" >nul

REM 验证安装
if exist "%TARGET_DIR%\SKILL.md" (
    echo.
    echo ✅ 安装成功！
    echo.
    echo Skill 已安装到: %TARGET_DIR%
    echo.
    echo 现在你可以在任何 Claude Code 窗口中使用这个 skill：
    echo   - 对 Claude 说: "发布视频到所有平台"
    echo   - 或使用配置文件: "使用 config.json 发布视频"
    echo.
    echo 注意: 使用前请确保目标项目包含必要的 Python 上传脚本
) else (
    echo.
    echo ❌ 安装失败: 无法验证安装
    exit /b 1
)

endlocal
