from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse


APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"

app = FastAPI(title="img2psd", version="0.1.0")


def _require_imagemagick() -> str:
    exe = shutil.which("magick")
    if not exe:
        raise HTTPException(
            status_code=500,
            detail=(
                "找不到 ImageMagick 的 `magick` 命令。"
                "请先安装 ImageMagick 并把 magick 加入 PATH。"
            ),
        )
    return exe


def _safe_suffix(filename: str | None) -> str:
    if not filename:
        return ".bin"
    suffix = Path(filename).suffix.lower()
    if suffix in {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".bmp", ".gif"}:
        return suffix
    return ".bin"


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    html_path = STATIC_DIR / "index.html"
    if not html_path.exists():
        raise HTTPException(status_code=500, detail="缺少 static/index.html")
    return HTMLResponse(html_path.read_text(encoding="utf-8"))


@app.get("/health")
def health() -> JSONResponse:
    ok = bool(shutil.which("magick"))
    return JSONResponse({"ok": True, "imagemagick": ok})


@app.post("/api/convert")
async def convert(file: UploadFile = File(...)) -> FileResponse:
    magick = _require_imagemagick()

    with tempfile.TemporaryDirectory(prefix="img2psd_") as tmp:
        tmpdir = Path(tmp)
        src = tmpdir / f"upload{_safe_suffix(file.filename)}"
        dst = tmpdir / "output.psd"

        try:
            content = await file.read()
        except Exception as e:  # pragma: no cover
            raise HTTPException(status_code=400, detail=f"读取上传文件失败：{e}")

        if not content:
            raise HTTPException(status_code=400, detail="上传文件为空")

        max_bytes = int(os.environ.get("IMG2PSD_MAX_BYTES", "31457280"))
        if len(content) > max_bytes:
            raise HTTPException(status_code=413, detail=f"文件过大（>{max_bytes} bytes）")

        src.write_bytes(content)

        cmd = [
            magick,
            str(src),
            "-alpha",
            "on",
            str(dst),
        ]

        try:
            proc = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=False,
            )
        except Exception as e:  # pragma: no cover
            raise HTTPException(status_code=500, detail=f"转换命令执行失败：{e}")

        if proc.returncode != 0 or not dst.exists() or dst.stat().st_size == 0:
            stderr = (proc.stderr or "").strip()
            stdout = (proc.stdout or "").strip()
            detail = "ImageMagick 转换失败。"
            if stderr or stdout:
                detail += f"\nstdout: {stdout}\nstderr: {stderr}"
            raise HTTPException(status_code=500, detail=detail)

        out_dir = APP_DIR / ".out"
        out_dir.mkdir(exist_ok=True)
        out_path = out_dir / f"{Path(file.filename or 'image').stem}.psd"
        shutil.copyfile(dst, out_path)

    return FileResponse(
        path=str(out_path),
        media_type="application/octet-stream",
        filename=out_path.name,
    )

