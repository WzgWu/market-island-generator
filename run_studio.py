# -*- coding: utf-8 -*-
"""
Market Island Studio - Python Local Server & Launcher
Zero-dependency: Uses only Python standard library!
"""
import os
import sys
import io

# Ensure UTF-8 output on Windows consoles
if sys.platform == "win32":
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
    except Exception:
        pass

import json
import base64
import webbrowser
import threading
from urllib.parse import urlparse, parse_qs
from http.server import HTTPServer, BaseHTTPRequestHandler

# Import generator from the same directory
import generator

PORT = 8765
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EDITOR_DIR = os.path.join(BASE_DIR, "editor")

last_exported_dir = ""

def choose_folder_dialog():
    """Opens a native Windows folder picker dialog."""
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        folder = filedialog.askdirectory(title="選擇行銷島輸出資料夾")
        root.destroy()
        return folder
    except Exception as e:
        print(f"[Warning] Failed to open folder picker: {e}")
        return ""

class StudioHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Keep console clean
        pass

    def send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        global last_exported_dir
        parsed = urlparse(self.path)
        path = parsed.path

        # API: Open folder in Windows explorer
        if path == "/api/open-folder":
            query = parse_qs(parsed.query)
            target = query.get("path", [""])[0] or last_exported_dir
            if target and os.path.exists(target):
                try:
                    os.startfile(target)
                    self.send_json({"success": True})
                except Exception as e:
                    self.send_json({"error": str(e)}, 500)
            else:
                self.send_json({"error": "Path does not exist"}, 400)
            return

        # Preview exported index.html
        if path.startswith("/preview-exported"):
            if last_exported_dir and os.path.exists(os.path.join(last_exported_dir, "index.html")):
                rel_path = path[len("/preview-exported"):].lstrip("/")
                if not rel_path or rel_path == "":
                    rel_path = "index.html"
                file_path = os.path.join(last_exported_dir, rel_path)
                if os.path.exists(file_path) and os.path.isfile(file_path):
                    self.serve_file(file_path)
                    return
            self.send_error(404, "Exported site not found or not yet generated.")
            return

        # Serve editor static files
        if path == "/" or path == "":
            file_path = os.path.join(EDITOR_DIR, "index.html")
        else:
            file_path = os.path.join(EDITOR_DIR, path.lstrip("/"))

        if os.path.exists(file_path) and os.path.isfile(file_path):
            self.serve_file(file_path)
        else:
            self.send_error(404, "File not found")

    def serve_file(self, file_path):
        ext = os.path.splitext(file_path)[1].lower()
        mime_types = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "application/javascript; charset=utf-8",
            ".json": "application/json; charset=utf-8",
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".svg": "image/svg+xml"
        }
        mime = mime_types.get(ext, "application/octet-stream")

        try:
            with open(file_path, "rb") as f:
                content = f.read()
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.send_header("Pragma", "no-cache")
            self.send_header("Expires", "0")
            self.end_headers()
            self.wfile.write(content)
        except Exception as e:
            self.send_error(500, f"Error reading file: {e}")

    def do_POST(self):
        global last_exported_dir
        parsed = urlparse(self.path)
        path = parsed.path

        # API: Open native Windows folder selector
        if path == "/api/select-folder":
            selected = choose_folder_dialog()
            self.send_json({"folder": selected})
            return

        # API: Export project
        if path == "/api/export":
            try:
                content_len = int(self.headers.get("Content-Length", 0))
                body = self.rfile.read(content_len).decode("utf-8")
                config = json.loads(body)
                output_dir = config.get("targetDir", "").strip()

                if not output_dir:
                    self.send_json({"error": "未提供輸出資料夾路徑！"}, 400)
                    return

                generator.generate_site(config, output_dir)
                last_exported_dir = output_dir
                print(f"[Success] Project exported successfully to: {output_dir}")
                self.send_json({"success": True, "outputDir": output_dir})
            except Exception as e:
                print(f"[Error] Failed to export: {e}")
                self.send_json({"error": str(e)}, 500)
            return

        self.send_error(404, "API endpoint not found")

class ReusableHTTPServer(HTTPServer):
    allow_reuse_address = True

def main():
    print("=" * 60)
    print("🏝️  行銷島生成器 (Market Island Studio)")
    print("=" * 60)
    print(f"啟動本地伺服器於 http://127.0.0.1:{PORT}")
    print("正在自動打開瀏覽器...")
    print("按 Ctrl + C 可隨時停止服務。")
    print("=" * 60)

    try:
        server = ReusableHTTPServer(("127.0.0.1", PORT), StudioHandler)
    except OSError:
        print(f"\n[提示] 伺服器已在背景運行中 (連接埠 {PORT})。正在自動開啟瀏覽器...")
        webbrowser.open(f"http://127.0.0.1:{PORT}")
        return

    # Open browser automatically after half a second
    threading.Timer(0.6, lambda: webbrowser.open(f"http://127.0.0.1:{PORT}")).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服務已停止。感謝使用行銷島生成器！")
        server.server_close()

if __name__ == "__main__":
    main()
