## Why

macOS 的 True Tone 在屏幕解锁后经常失效（系统设置显示为开启，但实际色温未生效）。当前 daemon 仅监听了 `NSWorkspaceDidWakeNotification`（休眠唤醒），缺少对 `NSWorkspaceScreensDidUnlockNotification`（锁屏解锁）的监听，导致用户从锁屏状态恢复时 True Tone 无法自动刷新。

## What Changes

- 在 daemon 事件循环中新增注册 `NSWorkspaceScreensDidUnlockNotification` 通知
- 解锁事件触发时，执行与唤醒事件相同的 True Tone 关闭→等待→重新开启流程
- 更新 README 和日志输出，准确反映同时支持唤醒和解锁两种事件

## Capabilities

### New Capabilities

- `unlock-event-handling`: 监听 NSWorkspaceScreensDidUnlockNotification，锁屏解锁后自动执行 True Tone 刷新

### Modified Capabilities

<!-- 无现有 spec 需要修改，此为首次添加 spec -->

## Impact

- 受影响文件：`daemon.py`（添加解锁通知注册）、`README.md`（更新事件描述）
- 无 API 变更、无依赖变更、无破坏性变更
- 系统要求不变：继续使用 NSWorkspace 通知机制，零额外开销
