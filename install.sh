#!/usr/bin/env bash
# install.sh — 安装 reopen-true-tone LaunchAgent
# 
# 重要：请确保运行此脚本的 Python 版本与 LaunchAgent 使用的版本相同。
# 如果有多个 Python 版本（如系统 Python 和 Homebrew Python），
# 请使用 `which python3` 确保一致性。
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DAEMON_PY="$SCRIPT_DIR/daemon.py"
PLIST_TEMPLATE="$SCRIPT_DIR/com.user.reopen-true-tone.plist"
PLIST_LABEL="com.user.reopen-true-tone"
LAUNCH_AGENTS_DIR="$HOME/Library/LaunchAgents"
PLIST_DEST="$LAUNCH_AGENTS_DIR/$PLIST_LABEL.plist"
LOG_DIR="$HOME/Library/Logs/reopen-true-tone"

# ── 颜色输出 ────────────────────────────────────────────────────────────────
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; CYAN='\033[0;36m'; NC='\033[0m'
info()    { echo -e "${CYAN}[INFO]${NC}  $*"; }
success() { echo -e "${GREEN}[OK]${NC}    $*"; }
warn()    { echo -e "${YELLOW}[WARN]${NC}  $*"; }
error()   { echo -e "${RED}[ERROR]${NC} $*"; exit 1; }

echo ""
echo "╔══════════════════════════════════════════╗"
echo "║      reopen-true-tone  安装程序           ║"
echo "╚══════════════════════════════════════════╝"
echo ""

# ── 1. 检查 Python3 ─────────────────────────────────────────────────────────
PYTHON3_PATH="$(which python3 2>/dev/null || true)"
[[ -z "$PYTHON3_PATH" ]] && error "未找到 python3，请先安装 Python 3"
info "Python3 路径: $PYTHON3_PATH"
PY_VER=$("$PYTHON3_PATH" --version 2>&1)
info "Python 版本: $PY_VER"

# ── 2. 检查 pyobjc ──────────────────────────────────────────────────────────
info "检查 pyobjc-framework-Cocoa…"
if ! "$PYTHON3_PATH" -c "from Cocoa import NSWorkspace" 2>/dev/null; then
    warn "pyobjc-framework-Cocoa 未安装，正在安装…"
    "$PYTHON3_PATH" -m pip install --user pyobjc-framework-Cocoa \
        || error "pyobjc 安装失败，请手动运行: pip3 install pyobjc-framework-Cocoa"
    success "pyobjc 安装完成"
else
    success "pyobjc-framework-Cocoa 已就绪"
fi

# ── 3. 检查 CoreBrightness / CBTrueToneClient 支持 ──────────────────────────
info "验证 CBTrueToneClient (CoreBrightness) API…"
if "$PYTHON3_PATH" - <<'EOF'
import ctypes, sys
try:
    import objc
    ctypes.cdll.LoadLibrary(
        "/System/Library/PrivateFrameworks/CoreBrightness.framework/CoreBrightness"
    )
    cls = objc.lookUpClass("CBTrueToneClient")
    c = cls.new()
    print(f"CBTrueToneClient OK | supported={c.supported()} available={c.available()} enabled={c.enabled()}")
except Exception as e:
    print("FAIL:", e, file=sys.stderr)
    sys.exit(1)
EOF
then
    success "CBTrueToneClient API 可用"
else
    warn "CBTrueToneClient 检测异常（可能不支持 True Tone 的机型），继续安装但功能可能无效"
fi

# ── 4. 创建日志目录 ─────────────────────────────────────────────────────────
mkdir -p "$LOG_DIR"
success "日志目录: $LOG_DIR"

# ── 5. 生成 plist ───────────────────────────────────────────────────────────
mkdir -p "$LAUNCH_AGENTS_DIR"

sed \
    -e "s|DAEMON_PATH_PLACEHOLDER|$DAEMON_PY|g" \
    -e "s|STDOUT_PATH_PLACEHOLDER|$LOG_DIR/stdout.log|g" \
    -e "s|STDERR_PATH_PLACEHOLDER|$LOG_DIR/stderr.log|g" \
    "$PLIST_TEMPLATE" > "$PLIST_DEST"

# 将 ProgramArguments 中 python3 替换为实际路径
sed -i '' "s|/usr/bin/python3|$PYTHON3_PATH|g" "$PLIST_DEST"

success "LaunchAgent plist 已写入: $PLIST_DEST"

# ── 6. 加载 LaunchAgent ─────────────────────────────────────────────────────
# 先卸载旧的（如果存在）
launchctl unload "$PLIST_DEST" 2>/dev/null && warn "已卸载旧版本" || true

launchctl load -w "$PLIST_DEST"
success "LaunchAgent 已加载并启动"

# ── 7. 验证运行状态 ─────────────────────────────────────────────────────────
sleep 2
if launchctl list | grep -q "$PLIST_LABEL"; then
    STATUS=$(launchctl list | grep "$PLIST_LABEL")
    success "守护进程运行中: $STATUS"
else
    warn "LaunchAgent 已加载但未在列表中（可能仍在启动中）"
fi

echo ""
echo "╔══════════════════════════════════════════╗"
echo "║           安装完成 ✓                      ║"
echo "╚══════════════════════════════════════════╝"
echo ""
info "日志位置: $LOG_DIR/daemon.log"
info "查看实时日志: tail -f \"$LOG_DIR/daemon.log\""
info "卸载: bash \"$SCRIPT_DIR/uninstall.sh\""
echo ""
