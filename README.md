# reopen-true-tone

> 解决 macOS「原彩显示」解锁后失效的问题。  
> 每次从**休眠唤醒**或**锁屏解锁**后，自动关闭再重新开启 True Tone。

## 背景

macOS 的「原彩显示」（True Tone）在系统设置里显示为「已开启」，但实际上在解锁后颜色明显偏暖/偏冷，  
说明硬件状态没有被正确恢复。本工具通过调用 `CoreDisplay` 私有框架强制刷新一次，触发硬件重新生效。

## 工作原理

```
解锁/唤醒事件
    └── NSWorkspaceDidWakeNotification
    └── NSWorkspaceScreensDidUnlockNotification
            │
            ▼
    CoreDisplay.DisplayServicesSetTrueToneEnabled(false)
            │  等待 1.5 秒
            ▼
    CoreDisplay.DisplayServicesSetTrueToneEnabled(true)
```

- 使用 **pyobjc** 监听 `NSWorkspace` 系统通知（无轮询，零 CPU 占用）
- 以 **LaunchAgent** 形式运行，用户登录后自动启动，崩溃后自动重启
- 使用 macOS 私有框架 `CoreDisplay`，不依赖任何第三方工具

## 系统要求

- macOS 11 Big Sur 及以上（支持 True Tone 的机型）
- Python 3（系统自带）
- `pyobjc-framework-Cocoa`（安装脚本自动安装）
  - 必须能从运行守护进程的 Python 版本中导入
  - 确保使用同一个 Python 版本运行 `install.sh` 和守护进程

## 安装

```bash
cd /path/to/reopen-true-tone
bash install.sh
```

安装脚本会自动：
1. 检查并安装 `pyobjc-framework-Cocoa`
2. 验证 `CoreDisplay` API 可用性
3. 生成并加载 LaunchAgent（开机自启）

## 运行守护进程

### 通过 LaunchAgent（推荐）
通过 `install.sh` 安装后，守护进程会自动启动，并在系统重启后继续运行。

### 直接运行（调试）
若要手动运行守护进程进行测试或调试：

```bash
python3 daemon.py
```

**重要**：直接运行时请确保：
1. 使用与 `install.sh` 相同的 Python 版本
2. 按 `Ctrl+C` 停止（不要强制终止）
3. 查看 `~/Library/Logs/reopen-true-tone/daemon.log` 中的日志

## 卸载

```bash
bash uninstall.sh
```

## 日志

```bash
# 实时查看日志
tail -f ~/Library/Logs/reopen-true-tone/daemon.log

# 查看最近 50 行
tail -50 ~/Library/Logs/reopen-true-tone/daemon.log
```

日志示例：
```
2026-05-06 19:30:01 [INFO] reopen-true-tone 启动 | PID: 12345
2026-05-06 19:30:01 [INFO] CoreDisplay 框架加载成功，True Tone 硬件支持: True
2026-05-06 19:30:03 [INFO] 启动时执行初始原彩重置…
2026-05-06 19:30:03 [INFO] 触发原彩重置 | 当前状态: 开启
2026-05-06 19:30:03 [INFO] 已关闭原彩显示，等待 2.0 秒…
2026-05-06 19:30:05 [INFO] 已重新开启原彩显示 | 最终状态: 开启✓
2026-05-06 19:30:05 [INFO] 守护进程已启动，等待唤醒/解锁事件…
...
2026-05-06 20:15:42 [INFO] 收到系统通知: NSWorkspaceScreensDidUnlockNotification
2026-05-06 20:15:42 [INFO] 触发原彩重置 | 当前状态: 开启
2026-05-06 20:15:42 [INFO] 已关闭原彩显示，等待 1.5 秒…
2026-05-06 20:15:44 [INFO] 已重新开启原彩显示 | 最终状态: 开启✓
```

## 手动管理 LaunchAgent

```bash
# 查看运行状态
launchctl list | grep reopen-true-tone

# 手动停止
launchctl unload ~/Library/LaunchAgents/com.user.reopen-true-tone.plist

# 手动启动
launchctl load -w ~/Library/LaunchAgents/com.user.reopen-true-tone.plist

# 重启
launchctl kickstart -k "gui/$(id -u)/com.user.reopen-true-tone"
```

## 故障排查

**Q: 安装后不生效？**  
查看日志确认是否有错误。若 CoreDisplay API 检测失败，可能是当前 macOS 版本的 API 名称有变化。

**Q: 提示 `pyobjc` 安装失败？**  
手动安装：`pip3 install pyobjc-framework-Cocoa`

**Q: 提示缺少 pyobjc，但已经安装了？**  
这通常是因为有多个 Python 版本在系统上运行，pyobjc 安装在不同的 Python 版本中。解决方案：
1. 找到当前在用的 Python 位置：`which python3`
2. 用该 Python 版本重新安装：`/usr/local/bin/python3 -m pip install pyobjc-framework-Cocoa`
3. 重新运行 `install.sh`

**Q: 守护进程反复启动（快速重启循环）？**  
查看日志中是否有 `[ERROR]` 信息。一般原因是：
1. 依赖检查失败 - 见上方 pyobjc 问题解决方案
2. CoreBrightness 框架不可用 - 某些 macOS 版本可能有差异

守护进程在依赖不满足时会**干净退出**（不是崩溃），LaunchAgent 会尊重这个退出，不会立即重启。

**Q: 不支持 True Tone 的机型（如老款 Intel Mac）？**  
启动时日志会提示 `当前设备可能不支持 True Tone`，但守护进程仍会继续运行。
