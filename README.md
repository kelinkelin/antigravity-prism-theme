<p align="center">
  <img src="vscode/icon.png" alt="Antigravity Prism" width="96" height="96" />
</p>

<h1 align="center">Antigravity Prism Theme</h1>

<p align="center">
  <b>Eye-friendly Obsidian Dark Theme for VS Code &amp; IntelliJ IDEA</b><br/>
  灵感源自 Antigravity 终端色彩，专为长时间阅读代码减负设计（深度适配 Java / Python / TypeScript / 集成终端）
</p>

<p align="center">
  <a href="https://github.com/kelinkelin/antigravity-prism-theme/releases/latest">
    <img src="https://img.shields.io/badge/Download-v1.0.0-89A8F2?style=flat-square" alt="Download v1.0.0" />
  </a>
  <img src="https://img.shields.io/badge/VS%20Code-1.75%2B-A792EA?style=flat-square" alt="VS Code 1.75+" />
  <img src="https://img.shields.io/badge/IntelliJ%20IDEA-2022.1%E2%80%932026.x%2B-E6AE65?style=flat-square" alt="IntelliJ IDEA 2022.1+" />
  <img src="https://img.shields.io/badge/License-MIT-86CA72?style=flat-square" alt="MIT License" />
</p>

---

## 护眼设计理念（Eye-Comfort Engineering）

- **抗光晕对比度（Anti-Halation）**：避免纯黑 `#000` 配纯白 `#FFF` 带来的 ~18:1 刺眼眩光与散光重影，将正文对比度精准收束在 **~11.4:1 – 12.4:1** 舒适区间。
- **等亮色相 + 降饱和**：提取自终端提示符与棱镜 Logo 的六大色相（薰衣草紫、矢车菊蓝、叶绿、暖琥珀、柔珊瑚、冰青）统一在柔和明度带，长时间扫读无需反复调焦。
- **Java / 强类型语言降噪**：弱化 `< > ( ) ; :: ->` 等高密度标点噪音，清晰区分**类/泛型（暖琥珀）**、**类型参数 `<T>` 与字段常量（冰青）**、**方法调用链（矢车菊蓝）**与**注解（柔珊瑚）**。
- **编辑器 ↔ 终端零色差**：集成终端采用同源调和的 ANSI 16 色，在代码与日志之间来回切换无视觉冲击。

## 内置 3 档护眼变体

| 变体 | 编辑区底色 | 侧栏/框架 | 正文前景色 | 推荐场景 |
|---|---|---|---|---|
| **Antigravity Prism Obsidian**（推荐） | `#121318` | `#0D0E12` | `#D4D7E2` | 日常主力开发，平衡层次感与防眩光 |
| **Antigravity Prism Deep** | `#0E0F13` | `#0A0B0E` | `#C8CCD8` | 深夜 / OLED 屏幕，最贴近原终端深邃感 |
| **Antigravity Prism Mist** | `#181A22` | `#13151C` | `#D6DAE5` | 雾面柔和低对比，适合 4+ 小时深度读源码 |

### 核心语法色板（Obsidian）

| 语法角色 | Hex | 灵感来源 |
|---|---|---|
| 关键字 (`public`, `async`, `return`) | `#A792EA` | 终端路径薰衣草紫 |
| 函数 / 方法调用 | `#89A8F2` | CLI 标题矢车菊蓝 |
| 字符串 | `#86CA72` | 终端提示符叶绿 |
| 类 / 接口 / 泛型类型 | `#E6AE65` | 棱镜顶部暖琥珀 |
| 注解 / 装饰器 / 数值 / JSX 标签 | `#E2826B` | 棱镜珊瑚橙 |
| 字段 / 常量 / 类型参数 `<T>` / 属性 | `#72C2D4` | 棱镜底部冰青蓝 |
| 标点与运算符 | `#7B8299` | 退居二线的柔灰蓝 |
| 注释 / Javadoc（斜体） | `#687088` | 清晰可读不抢戏 |

---

## 快速安装

前往 [Releases 页面](https://github.com/kelinkelin/antigravity-prism-theme/releases/latest) 下载对应安装包，或直接使用仓库 `dist/` 目录中的预构建文件。

### 1. VS Code / Antigravity IDE / Cursor

安装包：`dist/antigravity-prism-vscode-1.0.0.vsix`

- **命令行安装**：
  ```bash
  code --install-extension dist/antigravity-prism-vscode-1.0.0.vsix
  ```
- **界面安装**：打开 **Extensions（`⇧⌘X`）→ 右上角 `...` → Install from VSIX...**，选中 `.vsix` 后按 `⌘K ⌘T` 选择 **Antigravity Prism Obsidian / Deep / Mist**。

### 2. IntelliJ IDEA & 全家桶（PyCharm / WebStorm / GoLand / Android Studio）

完整 UI + 编辑器 + 终端插件：`dist/antigravity-prism-idea-1.0.0.jar`（兼容 `2022.1` – `2026.x+` 与 New UI）

- **推荐方式（完整 UI 主题插件）**：
  1. 打开 **Settings（`⌘,`）→ Plugins → 右上角齿轮 ⚙️ → Install Plugin from Disk...**
  2. 选择 `dist/antigravity-prism-idea-1.0.0.jar` 并重启 IDE
  3. 前往 **Settings → Appearance & Behavior → Appearance → Theme**，切换为 **Antigravity Prism Obsidian / Deep / Mist**
- **备用方式（仅导入编辑器配色 `.icls`）**：
  1. **Settings → Editor → Color Scheme → 齿轮 ⚙️ → Import Scheme → IntelliJ IDEA color scheme (.icls)**
  2. 选择 `idea/schemes/Antigravity_Prism_Obsidian.icls`（或 Deep / Mist）

---

## 本地构建与自定义调色

所有配色由单一数据源 `build_themes.py` 维护。修改顶部 `VARIANTS` 色值后运行：

```bash
python3 build_themes.py
```

即可一键同步重新构建并校验 VS Code `.vsix`、IntelliJ IDEA `.jar` 与 `.icls` 文件。

## License

[MIT](LICENSE)
