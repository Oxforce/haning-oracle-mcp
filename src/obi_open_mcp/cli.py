"""本机标准输入输出入口。"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
from .server import PublicService, compact, start_stdio

RELEASE_SHA256 = "9fa1685fea6884af2be78fe6bf005ab36040dd5aad211bf672694d4ffb294c43"
RELEASE_DOWNLOAD_URL = "https://github.com/Oxforce/haning-oracle-mcp/releases/download/v0.1.0/obi_public_clean.sqlite"
REMOTE_MCP_URL = "https://oracle.haning.me/mcp"


def main():
    parser = argparse.ArgumentParser(description="甲骨文辞例本机只读 MCP")
    parser.add_argument("--db", type=Path, help="发行数据库路径，也可设置 OBI_PUBLIC_DB")
    parser.add_argument("--verify-sha256", metavar="EXPECTED", help="校验独立取得的发行 SHA-256")
    parser.add_argument("--print-client-config", action="store_true", help="输出客户端配置示例")
    parser.add_argument("--verify-db", action="store_true", help="核对同版指纹、格式标记与数据库完整性")
    parser.add_argument("--download-help", action="store_true", help="显示数据附件与离线校验方法")
    args = parser.parse_args()
    if args.verify_sha256 and not re.fullmatch(r"[a-fA-F0-9]{64}",args.verify_sha256):
        parser.error("SHA-256 应为 64 位十六进制。")
    if sum((args.print_client_config, args.verify_db, args.download_help)) > 1:
        parser.error("请选择一种操作。")
    if args.download_help:
        print(
            "【方式 A · 免安装远程只读 MCP】直接连接 " + REMOTE_MCP_URL + "（Streamable HTTP，只读清洁层）。\n"
            "【方式 B · 本机离线数据库】下载同版本 GitHub Releases 附件：\n"
            "  curl -LO " + RELEASE_DOWNLOAD_URL + "\n"
            "将 obi_public_clean.sqlite、manifest.json、SHA256SUMS.txt 放入同一目录后执行：\n"
            "  shasum -a 256 -c SHA256SUMS.txt\n"
            "  obi-open-mcp --db \"$PWD/obi_public_clean.sqlite\" --verify-db"
        )
        return
    if args.print_client_config:
        path = str(args.db.expanduser().resolve()) if args.db else "<绝对路径>/obi_public_clean.sqlite"
        command = shutil.which("obi-open-mcp") or "obi-open-mcp"
        argv = ["--db", path]
        if args.verify_sha256:
            argv.extend(["--verify-sha256", args.verify_sha256])
        local_cfg = {"mcpServers": {"obi-open-mcp": {"command": command, "args": argv}}}
        remote_cfg = {"mcpServers": {"haning-oracle-mcp": {"type": "http", "url": REMOTE_MCP_URL}}}
        print(json.dumps({"Claude Desktop": local_cfg, "Cursor": local_cfg, "Remote Streamable HTTP": remote_cfg}, ensure_ascii=False, indent=2))
        return
    path = args.db or Path(os.environ.get("OBI_PUBLIC_DB","release_assets/obi_public_clean.sqlite"))
    if args.verify_db:
        import sqlite3
        digest = (args.verify_sha256 or RELEASE_SHA256).lower()
        try:
            service = PublicService(path, digest)
            try:
                if service.db.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                    raise ValueError
                print(compact({"build_id": service.dataset["build_id"], "database_sha256": digest, "quick_check": "ok"}))
            finally:
                service.db.close()
        except (OSError, ValueError, KeyError, sqlite3.Error):
            parser.exit(1, "数据库指纹、格式或完整性核验失败。\n")
        return
    start_stdio(path, args.verify_sha256 or RELEASE_SHA256)


if __name__ == "__main__":
    main()
