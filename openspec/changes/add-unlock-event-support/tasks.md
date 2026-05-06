## 1. 核心实现

- [x] 1.1 在 `run_event_loop()` 中 import `NSWorkspaceScreensDidUnlockNotification`
- [x] 1.2 注册解锁通知监听：调用 `nc.addObserver_selector_name_object_` 传入 `NSWorkspaceScreensDidUnlockNotification`
- [x] 1.3 添加解锁通知的日志输出：`"已注册通知: NSWorkspaceScreensDidUnlockNotification"`

## 2. 验证

- [ ] 2.1 手动测试：运行 daemon，锁屏后解锁，确认日志输出解锁事件并完成 toggle
- [ ] 2.2 手动测试：休眠唤醒，确认唤醒事件仍然正常工作
