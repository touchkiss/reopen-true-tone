#!/usr/bin/env python3
"""
reopen-true-tone daemon
监听 macOS 休眠唤醒 / 屏幕解锁事件，自动关闭再重新开启「原彩显示」(True Tone)。
解决系统设置里显示为开启、但解锁后实际已失效的问题。

原理：调用 CoreBrightness 私有框架的 CBTrueToneClient ObjC 类，
     执行 setEnabled_(False) → sleep → setEnabled_(True) 强制刷新硬件状态。

适用：macOS 14 Sonoma / 15 Sequoia / 26 Tahoe（已测试）
"""

import ctypes
import time
import logging
import os
import sys

# ── 日志配置 ─────────────────────────────────────────────────────────────────
LOG_DIR = os.path.expanduser("~/Library/Logs/reopen-true-tone")
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "daemon.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("reopen-true-tone")

# ── 模块级变量（延迟初始化） ─────────────────────────────────────────────────
_TrueToneClientClass = None
_CB_FRAMEWORK = (
    "/System/Library/PrivateFrameworks/CoreBrightness.framework/CoreBrightness"
)


# ── 依赖验证函数（前置检查） ──────────────────────────────────────────────────
def validate_dependencies() -> bool:
    """
    验证所有必需的框架依赖是否可用。
    返回 True 表示验证通过，False 表示存在错误。
    
    这是一个前置检查，在启动操作之前运行，确保：
    1. objc 模块可以导入
    2. Cocoa/Foundation 模块可以导入
    3. CoreBrightness 框架可以加载
    4. CBTrueToneClient 类可以实例化
    """
    global _TrueToneClientClass

    log.info("=" * 56)
    log.info("执行依赖验证…")
    log.info("Python 版本: %s", sys.version.split()[0])
    log.info("Python 位置: %s", sys.executable)

    # 检查 objc 导入
    try:
        import objc
        log.info("✓ objc 模块加载成功")
    except ImportError as e:
        log.error("✗ 无法导入 objc: %s", e)
        log.error(
            "  请运行: pip3 install pyobjc-framework-Cocoa"
        )
        log.error("  Python 搜索路径:")
        for path in sys.path:
            log.error("    - %s", path)
        return False

    # 检查 Cocoa/Foundation 导入
    try:
        from Cocoa import NSObject, NSWorkspace, NSWorkspaceDidWakeNotification
        from Foundation import NSRunLoop, NSDate
        log.info("✓ Cocoa/Foundation 模块加载成功")
    except ImportError as e:
        log.error("✗ 无法导入 Cocoa/Foundation: %s", e)
        log.error(
            "  请运行: pip3 install pyobjc-framework-Cocoa"
        )
        log.error("  Python 搜索路径:")
        for path in sys.path:
            log.error("    - %s", path)
        return False

    # 检查 CoreBrightness 框架加载
    try:
        ctypes.cdll.LoadLibrary(_CB_FRAMEWORK)
        log.info("✓ CoreBrightness 框架加载成功")
    except Exception as e:
        log.error("✗ 无法加载 CoreBrightness 框架: %s", e)
        log.error("  框架位置: %s", _CB_FRAMEWORK)
        return False

    # 检查 CBTrueToneClient 类
    try:
        _TrueToneClientClass = objc.lookUpClass("CBTrueToneClient")
        log.info("✓ CBTrueToneClient 类可用")
    except Exception as e:
        log.error("✗ 无法获取 CBTrueToneClient 类: %s", e)
        return False

    log.info("✓ 所有依赖验证成功，可以继续执行")
    return True


def _initialize_framework() -> bool:
    """
    初始化 CoreBrightness 框架。
    只在验证通过后调用。
    """
    global _TrueToneClientClass
    if _TrueToneClientClass is not None:
        return True

    try:
        import objc
        ctypes.cdll.LoadLibrary(_CB_FRAMEWORK)
        _TrueToneClientClass = objc.lookUpClass("CBTrueToneClient")
        return True
    except Exception as e:
        log.error("框架初始化失败: %s", e)
        return False


def _make_client():
    """创建 CBTrueToneClient 实例（轻量，每次使用后可丢弃）"""
    if _TrueToneClientClass is None:
        return None
    try:
        return _TrueToneClientClass.new()
    except Exception as e:
        log.error("CBTrueToneClient 实例化失败: %s", e)
        return None


def is_supported() -> bool:
    """检查当前硬件是否支持 True Tone"""
    c = _make_client()
    if c is None:
        return False
    try:
        return bool(c.supported()) and bool(c.available())
    except Exception:
        return False


def toggle_true_tone(delay: float = 1.5) -> None:
    """
    关闭 → 等待 delay 秒 → 重新开启原彩显示，强制刷新硬件状态。
    """
    if _TrueToneClientClass is None:
        log.warning("CoreBrightness 不可用，跳过")
        return

    client = _make_client()
    if client is None:
        return

    try:
        before = bool(client.enabled())
        log.info("触发原彩重置 | 当前状态: %s", "开启" if before else "关闭")

        client.setEnabled_(False)
        log.info("已关闭原彩显示，等待 %.1f 秒…", delay)
        time.sleep(delay)

        client.setEnabled_(True)
        after = bool(client.enabled())
        log.info("重新开启完成 | 最终状态: %s", "✓ 开启" if after else "✗ 开启失败")

    except Exception as e:
        log.error("原彩切换异常: %s", e)


# ── 事件监听（NSWorkspace 通知） ──────────────────────────────────────────────
def run_event_loop() -> None:
    """
    注册通知并进入 RunLoop：
      • NSWorkspaceDidWakeNotification               — 从休眠/睡眠唤醒
      • NSWorkspaceScreensDidUnlockNotification      — 锁屏解锁

    依赖验证已在启动时完成，这里假设所有必要的导入都可用。
    """
    # 显式导入（虽然已在验证中检查过，这里确保范围正确）
    try:
        from Cocoa import (
            NSObject,
            NSWorkspace,
            NSWorkspaceDidWakeNotification,
        )
        from Foundation import NSRunLoop, NSDate, NSString
        import objc as _objc
    except ImportError as e:
        log.error(
            "事件循环导入失败: %s（这不应该发生，因为依赖已在启动时验证）", e
        )
        sys.exit(1)

    # NSWorkspaceScreensDidUnlockNotification 尚未被当前 pyobjc 版本导出，
    # 但 macOS 12+ 原生支持此通知。直接用字符串注册，底层机制完全一致。
    UNLOCK_NOTIFICATION = NSString.stringWithString_(
        "NSWorkspaceScreensDidUnlockNotification"
    )

    class _WakeObserver(NSObject):
        def handleEvent_(self, notification):
            name = notification.name()
            log.info("收到系统通知: %s", name)
            toggle_true_tone(delay=1.5)

    observer = _WakeObserver.new()
    nc = NSWorkspace.sharedWorkspace().notificationCenter()

    # 注册唤醒通知
    nc.addObserver_selector_name_object_(
        observer,
        _objc.selector(observer.handleEvent_, signature=b"v@:@"),
        NSWorkspaceDidWakeNotification,
        None,
    )
    log.info("已注册通知: NSWorkspaceDidWakeNotification")

    # 注册解锁通知
    nc.addObserver_selector_name_object_(
        observer,
        _objc.selector(observer.handleEvent_, signature=b"v@:@"),
        UNLOCK_NOTIFICATION,
        None,
    )
    log.info("已注册通知: NSWorkspaceScreensDidUnlockNotification")

    log.info("守护进程就绪，等待唤醒/解锁事件…")

    loop = NSRunLoop.currentRunLoop()
    while True:
        loop.runUntilDate_(NSDate.dateWithTimeIntervalSinceNow_(1.0))


# ── 入口 ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    log.info("reopen-true-tone 启动 | PID: %d", os.getpid())
    log.info("日志: %s", LOG_FILE)

    # ── 阶段 1: 日志配置（已完成）
    # ── 阶段 2: 依赖验证（前置检查）
    if not validate_dependencies():
        log.error("=" * 56)
        log.error("依赖验证失败，无法继续。请修复上述错误后重试。")
        sys.exit(1)

    # ── 阶段 3: 初始化框架并启动
    log.info("=" * 56)
    
    if not _initialize_framework():
        log.error("框架初始化失败，退出")
        sys.exit(1)

    if not is_supported():
        log.warning("当前设备可能不支持 True Tone（supported/available 为 False），继续运行")

    # 启动时立即重置一次（处理开机 / 用户登录时已失效的状态）
    log.info("执行启动时原彩重置…")
    toggle_true_tone(delay=2.0)

    run_event_loop()
