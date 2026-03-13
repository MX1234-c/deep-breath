# 打包说明 (PyInstaller - Windows)

使用 PyInstaller 将「深呼吸辅助工具」打包为 Windows 单文件或单目录 exe。项目已提供 `logo.ico` 作为应用程序图标，可在打包时使用 `--icon=logo.ico` 参数。

## 环境准备

安装 PyInstaller：

```bash
pip install pyinstaller
```

在项目根目录（与 `breathing_assistant.py` 同级）下打开命令行执行下方命令。

---

## 方式一：单文件 + 无控制台（推荐）

生成一个单独的 exe，运行时不弹出黑色命令行窗口：

```bash
pyinstaller --onefile --windowed --name "深呼吸辅助工具" --icon=logo.ico breathing_assistant.py
```

- `--onefile`：打包成单个 exe
- `--windowed`：不显示控制台窗口（GUI 程序推荐）
- `--name`：生成的 exe 名称
- `--icon=logo.ico`：使用项目根目录的 `logo.ico` 作为应用程序图标

---

## 方式二：单目录

生成一个文件夹，内含 exe 和依赖，启动速度通常更快：

```bash
pyinstaller --onedir --windowed --name "深呼吸辅助工具" --icon=logo.ico breathing_assistant.py
```

- `--onedir`：输出为目录，exe 与 dll 等在同一文件夹
- `--icon=logo.ico`：使用项目根目录的 `logo.ico` 作为应用程序图标

---

## 方式三：包含 PySide6 全部资源（兼容性更好）

若运行 exe 报错缺少 Qt 插件或 DLL，可使用：

```bash
pyinstaller --onefile --windowed --name "深呼吸辅助工具" --icon=logo.ico --collect-all PySide6 breathing_assistant.py
```

- `--collect-all PySide6`：打包 PySide6 的插件与资源，体积更大但减少缺文件问题。
- `--icon=logo.ico`：使用项目根目录的 `logo.ico` 作为应用程序图标

单目录版本同理：

```bash
pyinstaller --onedir --windowed --name "深呼吸辅助工具" --icon=logo.ico --collect-all PySide6 breathing_assistant.py
```

---

## 输出位置

- 单文件：`dist/深呼吸辅助工具.exe`
- 单目录：`dist/深呼吸辅助工具/` 目录下的 exe 及依赖文件

中间文件在 `build/`，可删除；若需重新打包可删 `build` 和 `dist` 后再次执行上述命令。
