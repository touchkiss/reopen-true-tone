## ADDED Requirements

### Requirement: Daemon 监听屏幕解锁事件
daemon SHALL 注册 `NSWorkspaceScreensDidUnlockNotification` 通知，在用户从锁屏状态解锁时触发 True Tone 刷新。

#### Scenario: 锁屏解锁后 True Tone 被刷新
- **WHEN** 用户通过密码或 Touch ID 解锁屏幕
- **THEN** daemon 收到 `NSWorkspaceScreensDidUnlockNotification` 通知，执行完整的 toggle 流程：先关闭 True Tone → 等待 1.5 秒 → 重新开启 True Tone

### Requirement: 解锁事件日志记录
daemon SHALL 在收到解锁通知时将事件名称写入日志，与唤醒通知日志格式一致。

#### Scenario: 解锁事件被正确记录
- **WHEN** `NSWorkspaceScreensDidUnlockNotification` 触发
- **THEN** 日志输出 `"收到系统通知: NSWorkspaceScreensDidUnlockNotification"`，并随后记录 toggle 过程日志

### Requirement: 唤醒事件行为不变
daemon SHALL 继续监听 `NSWorkspaceDidWakeNotification` 并在休眠唤醒时执行 True Tone 刷新，与当前行为完全一致。

#### Scenario: 休眠唤醒后 True Tone 仍被刷新
- **WHEN** 系统从休眠状态唤醒
- **THEN** daemon 收到 `NSWorkspaceDidWakeNotification` 通知，执行 toggle 流程
