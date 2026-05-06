#!/usr/bin/env bash
# uninstall.sh — 卸载 reopen-true-tone LaunchAgent
set -euo pipefail

PLIST_LABEL="com.user.reopen-true-tone"
PLIST_DEST="$HOME/Library/LaunchAgents/$PLIST_LABEL.plist"

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; CYAN='\033[0;36m'; NC='\033[0m'
info()    { echo -e "${CYAN}[INFO]${NC}  $*"; }
success() { echo -e "${GREEN}[OK]${NC}    $*"; }
warn()    { echo -e "${YELLOW}[WARN]${NC}  $*"; }

echo ""
echo "╔══════════════════════════════════════════╗"
echo "║      reopen-true-tone  卸载程序           ║"
echo "╚══════════════════════════════════════════╝"
echo ""

if [[ -f "$PLIST_DEST" ]]; then
    info "卸载 LaunchAgent…"
    launchctl unload -w "$PLIST_DEST" 2>/dev/null || warn "LaunchAgent 未运行，跳过 unload"
    rm -f "$PLIST_DEST"
    success "已删除: $PLIST_DEST"
else
    warn "未找到 LaunchAgent plist，可能已卸载"
fi

echo ""
success "卸载完成。日志文件保留在 ~/Library/Logs/reopen-true-tone/"
info "如需删除日志: rm -rf ~/Library/Logs/reopen-true-tone"
echo ""
