## img2psd

本地 Web 小程序：上传图片（png/jpg/webp/tiff 等）并转换成 PSD 格式下载。

### 依赖

- Python 3.10+
- ImageMagick（需要包含 `magick` 命令，并能输出 PSD）

### 安装与运行（Windows）

1. 安装 ImageMagick，并确保 `magick` 在 PATH 里：
   - 终端里运行 `magick -version` 能看到版本信息即可
2. 在 `D:\img2psd` 目录创建虚拟环境并安装依赖：

```bash
cd /d D:\img2psd
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

3. 启动服务：

```bash
uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

4. 打开浏览器访问：

- `http://127.0.0.1:8000/`

### 说明

- 该转换默认会尽量保留透明通道（例如 PNG 的 alpha）。
- 输出 PSD 是“单图层”结构（最通用、最稳定）。如果你想要多图层 PSD，我也可以扩展。

