## Context

当前 `daemon.py` 的 `run_event_loop()` 仅注册了 `NSWorkspaceDidWakeNotification`，在休眠唤醒时触发 True Tone 刷新。但用户从锁屏界面解锁时，True Tone 同样会失效，而该场景未覆盖。

macOS NSWorkspace 提供了 `NSWorkspaceScreensDidUnlockNotification`，与 `NSWorkspaceDidWakeNotification` 触发时机不同：
- **DidWake**：系统从休眠/睡眠状态恢复时广播
- **ScreensDidUnlock**：用户输入密码或 Touch ID 解锁屏幕时广播（无论系统是否曾休眠）

两者互不重叠，需要同时监听。

## Goals / Non-Goals

**Goals:**
- 在现有事件循环中新增 `NSWorkspaceScreensDidUnlockNotification` 监听
- 解锁事件触发后执行与唤醒事件相同的 toggle 流程（关闭→等待→重新开启）
- 日志区分两类事件来源

**Non-Goals:**
- 不修改 toggle 逻辑本身（toggle_true_tone 不变）
- 不引入新依赖
- 不改变 LaunchAgent 配置
- 不处理显示器物理连接/断开事件（NSWorkspaceScreensDidSleep/DidWake）

## Decisions

### 决策 1：共用同一个 observer 和 handler

新增通知注册时，复用现有 `_WakeObserver` 类和 `handleEvent_` 方法，仅需调用 `addObserver_selector_name_object_` 注册第二个通知名。

**理由**：两类事件的处理逻辑完全相同（toggle true tone），无需创建独立的 observer 或 handler。减少对象分配，保持简洁。

**替代方案**：创建独立的 `_UnlockObserver` 和 handler。放弃原因——无差异化处理需求，增加无谓的代码量。

### 决策 2：日志中区分事件来源

在 `handleEvent_` 中根据 `notification.name()` 自动输出具体通知名（现有日志已包含此信息），无需额外改动。

**理由**：当前日志行 `"收到系统通知: %s"` 已打印通知名，自然区分 `NSWorkspaceDidWakeNotification` 和 `NSWorkspaceScreensDidUnlockNotification`。

## Risks / Trade-offs

- **[低风险] 短时间内连续触发**：用户唤醒后立即解锁，可能在 1.5s 延迟内连续两次 toggle。会触发两次关闭→开启周期，色温短暂波动但最终状态正确。概率极低，无需引入去抖机制。
- **[低风险] 旧版 macOS 兼容性**：`NSWorkspaceScreensDidUnlockNotification` 在 macOS 10.8+ 可用，当前目标为 macOS 14+，无兼容问题。

## Open Questions

<!-- 无 -->
