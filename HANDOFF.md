# WaveDromGen 项目交接文档

- 对应版本：**v2.4.0**（以 `git log -1` 为准）
- 文档整理日期：2026-12-26
- 仓库：<https://github.com/Nymph-K/wavedromgen>
- 最新发布：<https://github.com/Nymph-K/wavedromgen/releases/tag/v2.4.0>
- 许可证：MIT（原作者 Henson / blueyesess 及贡献者；v2 基于 WaveDrom 的 MIT 渲染几何重写）

> 本文面向接手维护者，覆盖：当前状态、运行/构建/测试/发布流程、代码结构与关键设计、已知限制和维护入口。更详细的使用说明见 [README.md](README.md) / [README_cn.md](README_cn.md)，版本历史见 [CHANGELOG.md](CHANGELOG.md)。

---

## 1. 项目是什么

WaveDromGen 是一个基于 **Python + PySide6（Qt 6）** 的桌面数字时序图编辑器：

- 用 **WaveJSON**（兼容 [WaveDrom](https://wavedrom.com)）描述时序图；
- 图形界面直接编辑波形（点选、框选、插入/删除、插入模式、分组、复制粘贴等）；
- 内置轻量级 JSON/JSON5 编辑器，**双向实时同步**波形与文本；
- 使用 WaveDrom 官方皮肤符号与 brick 算法（Python 移植）在 `QPainter` 上渲染，支持 PNG/SVG 导出；
- 支持 Windows 单文件 exe 发布（PyInstaller）。

v2.0 是把原 v1（Tkinter）重写为 Qt 的版本；v2.1 → v2.3 是连续的增强/修复版本（见第 4 节）。

---

## 2. 当前交付状态

| 项目 | 状态 |
|---|---|
| 分支 / 提交 | `main`：v2.3.0 功能提交 `e3682ac` + 交接文档提交（见 `git log -1`）；工作区干净，无未提交改动 |
| 应用版本 | `v2.4.0`（`WaveDromGen/__init__.py` 与 `pyproject.toml` 两处同步） |
| 标签 | `v2.4.0`、`v2.3.0`、`v2.2.0`、`v2.1.0`、`v2.0.0`、`v1.3.0` 等 |
| 最近发布 | **v2.4.0**：<https://github.com/Nymph-K/wavedromgen/releases/tag/v2.4.0> |
| 发布附件 | `WaveDromGen.exe`，47,516,540 字节，SHA-256 `EDA1A71FD68634EB57F533523D0D37F084F5A2ED28A4D01923A4572E0623459A` |
| 旧版本 | v2.1.0 / v2.2.0 的 Release 说明已加“由更新版本取代”的指引，附件保留 |
| CI | GitHub Actions `tests`：main 推送 + tag 推送两次运行均成功 |
| 测试 | 92 个（39 核心 + 53 GUI 离屏测试）全部通过；`ruff` 无告警 |
| 本地构建产物 | `dist/WaveDromGen.exe`（被 `.gitignore` 忽略，不进仓库） |

远程仓库：`origin` 为 `git@github.com:Nymph-K/wavedromgen.git`。历史推送/发布曾使用 HTTPS + 临时 GitHub Token（见第 10 节安全注意事项，**不要**把 Token 写入文档、脚本或 git remote）。

---

## 3. 开发环境与依赖

- **Python 3.10+**（开发/验证使用 3.12.5）
- 运行依赖（[requirements.txt](requirements.txt) / `pyproject.toml`）：
  - `PySide6>=6.6,<7`（验证使用 6.10.0）
  - `json5>=0.9.14`（可选解析宽松 JSON5；缺失时退化为标准 JSON）
- 构建依赖：`pyinstaller>=6.0`（验证使用 6.22.3）
- 开发依赖：`ruff>=0.6`（验证使用 0.17.2）
- 主要目标平台：Windows 10/11；Qt 代码本身跨平台，CI 在 `windows-latest` 上跑测试、在 `ubuntu-latest` 上跑 ruff。

用户配置存储位置（[settings.py](WaveDromGen/settings.py)）：

| 平台 | 路径 |
|---|---|
| Windows | `%APPDATA%\WaveDromGen\settings.json` |
| Linux | `~/.config/WaveDromGen/settings.json` |
| macOS | `~/Library/Application Support/WaveDromGen/settings.json` |

设置键（`DEFAULTS`）：`language`、`theme`、`view_mode`、`live_json_sync`、`auto_extend_clocks`、`auto_advance_cell`、`show_grid`、`editor_wrap`、`editor_font_size`、`editor_indent`、`json_indent`、`zoom`、`window_geometry`、`window_state`、`splitter`、`recent_files`、`last_directory`、`export_directory`、`shortcuts`、`show_shortcut_help_on_start`、`link_wave_skin_to_theme`、`light_skin`、`insert_mode_default` 等。

---

## 4. 快速开始与常用命令

```bash
# 安装依赖
python -m pip install -r requirements.txt

# 运行（可带文件路径直接打开）
python main.py
python main.py examples/groups.json

# 运行全部测试（离屏 Qt；约 1.5～2 分钟）
QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -v

# 代码检查
python -m ruff check WaveDromGen tests main.py package2exe.py

# 打包 Windows 单文件 exe（PyInstaller）
python -m pip install pyinstaller
python package2exe.py          # 输出 dist/WaveDromGen.exe
```

Windows PowerShell 设置环境变量可用 `$env:QT_QPA_PLATFORM='offscreen'`；Git Bash 下用上一节的写法。

### 示例文件

| 文件 | 内容 |
|---|---|
| `examples/demo.json` | UART 风格 6 行波形、总线 data、head/foot、tick |
| `examples/ddr_read.json` | WaveDrom 教程的 DDR 读事务：`period`、`phase`、总线、data |
| `examples/groups.json` | 嵌套分组（Master/ctrl、Slave/ctrl）、`{}` 空行、数组 `data` |
| `examples/arrows.json` | `node` + `edge` 箭头/尖折线、JSONML `head`、未知顶层字段保留 |

---

## 5. 版本演进与已实现功能

### v2.0.0（Qt 重写基线）

- 交互式 Qt 画布 + WaveDrom brick 渲染移植 + 官方皮肤（default/lowkey/narrow/dark）；
- 双击内联编辑信号名/data 标签；行号栏拖动排序；上下/左右分栏；
- 时钟自动扩展；信号增删改、复制/剪切/粘贴/克隆；
- 矩形框选 + 波形字符批量写入；
- JSON/JSON5 编辑器：行号、语法高亮、查找替换、格式化、错误行标记、实时/手动同步；
- 偏好设置（快捷键可配置、冲突检测）、中英文界面、浅/深色主题；
- PNG/SVG 导出、ASCII 预览、关系/节点标注；
- 单元测试 + 离屏 GUI 测试；单文件 exe 打包脚本。

### v2.1.0（WaveDrom 兼容、分组、周期编辑、多标签）

- **信号分组**（含嵌套）：模型用真正的树保存分组，不被展平；点击括号选中整组，双击重命名；`Ctrl+G` 分组、`Ctrl+Shift+G` 取消分组；分组可作为整体复制/剪切/粘贴/克隆/移动/删除；画布与 PNG/SVG 导出绘制分组括号与旋转组名。
- **`{}` 空行**：读写与渲染保留，可插入（`Ctrl+Shift+Insert`）。
- **data 数组**：GUI 编辑标签后写成 `"data": ["head", "body", "tail"]`；未编辑的字符串 data 原样保留。
- **波形图设置对话框**（`Ctrl+Alt+G`）：skin、hscale、head/foot 文本、tick、tock、every；信号属性对话框与右键菜单可改 `period`/`phase`。
- **插入模式**：鼠标中键切换；`Ctrl+Shift+←/→` 在选区前/后插入一个周期（多行同时）；`Del` 真删除选中周期，`Shift+Del` 仍为置 `.`。
- **多标签**：每个文件独立 tab，保存各自的编辑器文本、选区、缩放、滚动位置；支持跨标签/窗口复制粘贴（剪贴板携带完整分组）。
- **右侧空白 cycle**：可选中、可向右持续拖动（画布自动加宽/滚动）并编辑。
- **时钟自适应**双向：最长信号变长/变短时 clk 随之伸缩。
- **Enter/Tab 跳转规则**：Enter 跳到下一个信号名，Tab 跳到下一个 data 标签（仍可互达）；`Ctrl+Enter` 新建信号后直接进入名称编辑；新信号长度取 clk 长度。
- 长信号名时拖动手柄固定左对齐；深色主题自动切 dark 波形皮肤；导出默认用当前文件名并记住导出目录。
- JSON 同步与“格式化 JSON”往返保留分组、空行、`edge` 箭头/尖折线、JSONML head/foot、未知字段。
- 新增示例 `groups.json`、`arrows.json`。

### v2.2.0（波形面板、插入光标、多行插入、块编辑）

- **波形按钮面板**（画布上方）：常用字符按钮、INS 插入模式按钮、左右插入周期、删除周期、`{}` 空行。
- **插入光标**：插入模式高亮目标列并绘制 I 形竖线光标；状态栏显示 `INSERT` 与提示。
- **鼠标中键拖动**：在行号区或波形上拖动选中多行/区域并自动开启插入模式；输入字符同时插入所有选中行。
- **多行选中同步编辑器**：对应信号的 `wave` 行高亮（v2.3 进一步只高亮 wave 字符串本身）。
- **矩形块复制/粘贴**：复制保留行列结构；粘贴按块写入；单行块粘贴到单格时连续填入多个 cycle。
- **自动前进可开关**：首选项 → 行为中可关闭；开启时即使输入字符与当前格相同也前进到下一周期。
- 修复：编辑其他行时空白行被填充 `0.....`（现在只扩展实际编辑的行）；分组名被括号遮挡/截断；空白 cycle 输入 `.` 无反应；清除单元格不再创建新 cycle。

### v2.3.0（当前最新，2026-10-31）

- 面板新增 **分组 / 取消分组** 按钮（Group / Ungroup）。
- 面板按 WaveDrom 编辑器格式分组着色：`绘制` 标签 → 电平 `0 1 x z .`（白）→ 总线 `= 2 3 4 5 6 7 8 9 u d`（青绿）→ 时钟 `p n P N h l H L`（淡紫）→ 特殊 `| < >`（橙色），组间分隔线；新增 6–9、P/N/L/H、`| < >` 与中英文提示。
- 多行选中时 JSON 编辑器**只高亮**各信号的 `wave` 字符串（不再选中中间的 JSON 文本）。
- 画布 `Ctrl+C`/`Ctrl+V` 上下文相关：选中波形单元格 → 复制/粘贴矩形波形块；选中信号行/分组 → 复制/粘贴完整 WaveJSON 信号；`Ctrl+Shift+C/V` 始终按波形块处理。
- 中文界面下补全 **首选项**（常规 + 快捷键全部控件/提示/按钮）、**波形图设置**、**信号属性**对话框的中文化。

---

## 6. 代码结构与模块职责

```text
wavedromgen/
  main.py                 入口：调用 WaveDromGen.app.run(sys.argv)
  package2exe.py          PyInstaller 单文件打包脚本
  pyproject.toml          包元数据、依赖、ruff 配置（版本号同步点）
  requirements.txt        运行依赖
  README.md / README_cn.md / CHANGELOG.md / HANDOFF.md
  asset/                  应用图标、README 截图（md/）、logo
  examples/               示例 WaveJSON（demo/ddr_read/groups/arrows）
  tests/                  test_core.py（模型/渲染/设置/快捷键）、test_gui.py（离屏 GUI）
  .github/workflows/tests.yml   测试 + lint 工作流
  WaveDromGen/
    __init__.py           __version__、__app_name__
    __main__.py           python -m WaveDromGen 入口
    app.py                ~2500 行：主窗口、文档标签、动作分发、菜单/工具栏、
                          波形面板、上下文剪贴板、设置/主题应用、导出、打开/保存、
                          最近文件、状态栏
    model.py              ~1890 行：WaveDocument（分组树、行/列/时钟/单元格操作、
                          撤销/重做快照、JSON5 解析、序列化）、SignalRow、Group、
                          RawEntry、GroupSpan、Selection
    waveview.py           ~1420 行：WaveCanvas（鼠标/键盘交互、内联编辑器、选区、
                          插入模式、中键拖动、块的复制粘贴文本）、WaveView（滚动区域）
    renderer.py           ~980 行：WaveRenderer（QPainter 绘制波形、分组、名字、
                          data 标签、节点/边、选区、插入光标、chrome）、
                          PaintState、pixmap_for_document（PNG 导出）
    image_meta.py         ~195 行：PNG（iTXt/tEXt/zTXt）与 SVG（<metadata>）内嵌
                          WaveJSON 附加信息的写入与读取
    editor.py             ~1030 行：JsonPanel + CodeEditor（行号、高亮、查找替换、
                          智能缩进、错误标记、wave 行/字符高亮）
    layout.py             ~660 行：DiagramLayout（几何、行/列命中、分组括号布局、
                          data target、编辑目标、刻度标签）
    dialogs.py            ~940 行：SettingsDialog、DiagramSettingsDialog、
                          RowPropertiesDialog、RelationDialog、AsciiDialog、
                          ShortcutHelpDialog、AboutDialog（中英文）
    shortcuts.py          ~215 行：ActionDef 注册表、默认快捷键（72 个动作）、
                          ShortcutRegistry（解析/冲突/规范化）、apply_to_actions
    settings.py           默认值、JSON 持久化、recent files、shortcuts、deep merge
    theme.py              浅/深 Theme 定义、build_stylesheet（含面板配色）、apply_theme
    skins.py              加载 resources/skins.json、SVG 符号转 QPainterPath、
                          皮肤文字/背景色、字体
    svgpath.py            SVG path d 属性解析
    wavedrom_render.py    WaveDrom brick/marker 算法的 Python 移植、sanitize_wave_char、
                          clock_extension、row_time_units
    ascii_render.py       ASCII 预览
    icons.py              内联 SVG 图标生成
    resources/skins.json  WaveDrom 官方皮肤符号（MIT）
```

---

## 7. 核心设计说明

### 7.1 数据模型（`model.py`）

- **信号树是唯一数据源**：`WaveDocument.signal_tree` 为 `SignalRow | Group | RawEntry` 的嵌套列表；`Group.children` 可再包含 `Group`/`SignalRow`/`RawEntry`。
  - `SignalRow` 包装一条 WaveJSON 行（`OrderedDict` 保留字段与未知字段）；空字典 `{}` 行由 `to_dict()` 原样输出 `{}`。
  - `Group(name, children)` 表示 `["name", {...}, [...]]`；`RawEntry` 原样保留无法识别的 signal 条目（如空数组、标量），不丢数据。
- **扁平视图 `doc.rows`**：每次结构变更后由 `_rebuild_rows()` 从树重建，供渲染/按行索引编辑使用；树操作内部用 `_row_index`（SignalRow 对象 → 扁平索引）与 `_locate_row`/`_row_chain`。
- **分组操作**：`group_rows(indices, name)`、`ungroup_rows(indices)`、`rename_group(row_index, name)`；整棵子树被选中时复制/移动以分组为单位（`_collect_nodes`）。
- **撤销/重做**：基于 JSON 快照。任何修改前调用 `_record(tag, coalesce=...)` 保存 `snapshot()`；`undo()`/`redo()` 弹出栈并 `_restore_snapshot`（重新 `_apply_dict`）。`_dirty` 与 `_saved_snapshot` 对比由 `load_dict`/`mark_saved` 维护。
- **序列化**：`dump_dict()` 保留顶层字段顺序（`_fields`），`signal`/`edge`/`config` 特判；未知顶层/行内字段原样回写；`to_json_text(indent)` 输出 UTF-8 规范 JSON。
- **JSON5**：`parse_json_text()` 先试标准 `json`，失败再用 `json5`；错误带行列信息（`DocumentError`）。保存时统一输出标准 JSON（JSON5 注释不会保留）。
- **data 标签**：`SignalRow.data_items()` 同时接受字符串（按空白分割）与数组；`set_data_label()`/`update_row()` 编辑时强制写为数组；未编辑的数据保持原类型。
- **时钟**：`is_clock` 依据名称包含 `clk`/`clock`（不区分大小写）。`clock_target_units()` 取非时钟行中最大时间长度（无则取时钟自身最大值）；`fit_clocks()` 让所有时钟行用 `SignalRow.fit_clock()` 精确伸缩到目标；`insert_text_rows`/`apply_wave_chars`/`apply_wave_block` 等修改后会自动调用（`auto_extend_clocks` 为真时）。`reference_columns()` 用于新建信号长度（有时钟取时钟长度，否则取最长的列数/默认 20）。
- **单元格操作**：
  - `apply_wave_chars(cells, char, tag)`：只扩展**收到字符的行**（这是 v2.2 修复空白行被填充的关键），返回修改/扩展计数；`clear_cells` 只清已有单元格，不创建新周期。
  - `apply_wave_sequence(cells, chars)`：把字符序列按行主序写入 cell 列表。
  - `apply_wave_block(top, left, text)`：按行把多行文本粘贴到矩形块；无效字符跳过，必要时扩展对应行。
  - `delete_cells(cells)`：按行把选中列拆成连续区间真正删除（`SignalRow.delete_wave`），并同步裁剪 `node`。
  - `insert_text_rows(indices, column, chars)`：在指定列前插入，支持多行；`insert_cells(rows, column, count)` 插入 `.` 周期。
- **选区**：`Selection(row0, col0, row1, col1)`，`normalized()` 归一化；`cell_count(rows)` 统计有效单元格。

### 7.2 几何与渲染（`wavedrom_render.py` → `layout.py` → `renderer.py`）

- `wavedrom_render.parse_wave_lane(wave, period, phase, hscale)`：WaveDrom 算法的 1:1 Python 移植，把 wave 字符串展开为半周期 brick 序列（`pclk`/`nclk`/`vvv-2` 等）；`lane_layout(row, hscale)` 返回 `BrickLayout`（bricks、data markers、x_offset、period 等），空 wave 行返回空 bricks。
- `DiagramLayout`（`layout.py`）：根据文档与 zoom 计算整体宽高、gutter 宽度（行号列 + 分组列 + 拖动手柄 + 最宽名称）、`wave_origin`、每行 `RowLayout`（slot_top、char_width、char_x0、name_rect、handle_x、data_targets）以及 `GroupLayout`（括号 x、top/bottom、旋转组名位置）。
  - 分组层级宽度 `GROUP_LEVEL_WIDTH = 26px`（×zoom）；组名位于括号左侧 17px 的独立列，`name_rect` 宽 18px，不再与括号重叠；`_build_groups` 按 `doc.group_spans()` 生成。
  - 命中测试：`row_at`、`cell_at`、`char_at`、`group_at`（按最近括号选最内层分组）、`edit_targets`/`next_target_of_kind`（Enter 找 name、Tab 找 data）。
  - 右侧空白列：`max_column()` 允许超过 wave 长度；`extra_units` 让画布在向右拖动时自动加宽。
- `WaveRenderer.paint()`（`renderer.py`）绘制顺序：背景 → chrome 背景/网格 → head/foot → 行背景 → 波形 → gaps → 选区 → 分组（屏幕与导出都画）→ 信号名/拖动手柄 → data 标签 → 节点/边 → 插入光标 → chrome 前景 → 拖动指示 → 空状态。
  - `PaintState`：`selection`、`active_cell`、`hover_cell`、`row_selection`（行索引元组）、`drag`、`editing_target`、`focused`、`show_chrome`、`show_selection`、`insert_mode`。
  - `_paint_insert_caret`：插入模式下在 `active_cell` 列画高亮带 + I 形竖线（跨 `selection` 的所有行或 `row_selection` 行）。
  - 导出：`pixmap_for_document(doc, zoom=2.0)` 生成 PNG（chrome=False，仍绘制分组与 head/foot）；SVG 由 app 的 `_export_svg` 用 `QSvgGenerator` + `WaveRenderer` 绘制。

### 7.3 交互画布（`waveview.py`）

- `InlineEditor(QLineEdit)`：Enter 提交并跳下一个 name（Shift+Enter 上一个），Tab 提交并跳下一个 data（Shift+Tab 上一个），Esc 取消，失焦提交。提交码：`COMMIT_FOCUS_OUT=0`、`COMMIT_NEXT_DATA=±1`、`COMMIT_NEXT_NAME=±2`。
- `WaveCanvas` 信号：`documentEdited(str)`、`selectionChanged()`、`cursorInfoChanged(str)`、`contextMenuRequested(QPoint,int,int)`、`ensureVisibleRequested(QRectF)`、`zoomChanged(float)`、`toolChanged(str)`、`editStateChanged(bool)`、`insertModeChanged(bool)`、`waveFocusChanged(object, int, int)`（第一个参数为行索引列表）、`groupRenameRequested(int,int)`。
- 鼠标状态机 `_mode`：`selecting`（左键拖选单元格）、`painting`（工具绘制）、`row-press`/`group-press`（行号/分组括号按下，拖动排序）、`middle-select`/`middle-rows`（中键手势）。
  - 左键在行号区/分组括号：选中行（Ctrl 切换、Shift 范围、拖动排序并保持分组）。
  - 左键在波形：单元格选择/工具操作；`_grow_view_for(col)` 自动扩大 `extra_units` 并刷新。
  - 中键按下 `_start_middle_gesture`：记录按下位置，不立即切换模式；移动超过 4px 转为多行/多列选区并开启插入模式；松开时若未拖动则调用 `_toggle_insert_at` 切换插入模式。
  - 键：`Del`/`Backspace`（`_delete_at_cursor`：多格选区真删除所有选中单元格；单格时 Del 删除当前周期，Backspace 删除前一周期并把光标左移）、方向键（Shift 扩展）、`F2` 编辑、`Esc` 退出插入/工具/清空选择、Tab/Enter 打开名称编辑器、普通 wave 字符 `_type_wave_char`。
- 插入模式：`insert_mode` 标志；`_insert_targets()` 返回当前 `selection` 的行，否则 `_selected_rows`，否则当前活动行；`_insert_at_cursor(char)` 调用 `doc.insert_text_rows(rows, col, char)`，列前进 1，重建 `Selection(rows[0], next_col, rows[-1], next_col)`，`refresh()` 后发 `documentEdited("insert")`；`set_insert_mode()` 更新光标形状并发 `insertModeChanged`。
- `_type_wave_char`：非插入模式写入 `selected_cells()`；单格且 `auto_advance` 时**无论是否改变/字符是否相同**都把 `active_cell`/`selection` 前进一列（`_grow_view_for(next_col)`），`changed or advanced` 都刷新；`documentEdited.emit("wave")` 仅在 `changed` 时发。
- 块复制文本：`cell_text()` 返回每行从选中最小列到最大列的字符（越界用 `.`）；`apply_wave_block(text)` 解析多行：单行且选区多格 → `apply_wave_sequence`（行主序）；单行单格 → `apply_wave_block`（横向铺开）；多行 → 按矩形块 `apply_wave_block`。
- 内联编辑 `open_editor`/`_commit_editor`/`_advance_editor`：名称与 data 编辑器位置随布局计算；`_apply_edit` 调用 `doc.set_name`/`set_data_label`/`set_node` 后发 `documentEdited`。
- `WaveView(QScrollArea)`：承载画布、保持画布最小尺寸、`ensure_rect_visible`、Ctrl+滚轮缩放、Shift+滚轮横向滚动、`set_view_background`。

### 7.4 主窗口与标签（`app.py`）

- `DocTab` 数据类：`doc`、`editor_text`、`selection`、`active_cell`、`selected_rows`、`zoom`、`scroll`、`title`。`MainWindow` 维护 `self.tabs: list[DocTab]`、`self._active_tab`。
- **单套共享控件**：`wave_view`/`editor_panel` 只有一套；切换标签时 `_capture_tab_state()` 保存当前状态，`_activate_tab(index)` 调用 `_set_document(tab.doc, editor_text=tab.editor_text)` 后 `_apply_tab_state(tab)` 恢复选区/缩放/滚动。`_set_document` 在恢复的编辑器文本与模型 JSON 不一致时会 `_apply_editor_text`（以保留未应用的文本/错误）。
- `QTabBar#DocumentTabs` 在多于 1 个标签时显示（可移动、可关闭、可滚动）；`_close_tab`/`_maybe_save` 处理脏文档保存提示；`closeEvent` → `_confirm_close_all_tabs`。
- 打开文件：`open_file(path)` 若该路径已打开则切换；未修改的默认未命名标签会被新文件替换；否则 `_new_tab(doc)`。`settings.add_recent(path)`。
- **动作/菜单/快捷键**：`_create_actions()` 依据 `ShortcutRegistry` 的 `ACTIONS` 生成 QAction；`_configure_shortcuts` 用 `apply_to_actions` 应用用户映射；canvas 作用域动作 addAction 到 `canvas`（`WidgetWithChildrenShortcut`），app 作用域在窗口上；`_dispatch` 字典把 action id 映射到处理函数；`_update_actions()` 统一维护 enabled/checked 状态。
- **波形面板**：`_create_ui` 在 `main_toolbar` 下 `addToolBarBreak` 后添加 `palette_bar`（`QToolBar#WavePalette`）；`PALETTE_GROUPS` 定义 4 组字符（level/bus/clock/special），`_WAVE_TOOLTIPS` 提供中英提示；`_palette_button(text, tooltip, callback, checkable=..., category=..., width=...)` 设置动态属性 `paletteClass` 并 unpolish/polish 让 QSS 生效；`_populate_palette` 先清理旧按钮再构建：`绘制/Draw` 标签 + 4 组字符 + 分组/取消分组 + INS + `<| cycle` + `cycle |>` + Del + `{}`；`retranslate_ui` 时重建。
  - 按钮回调：`_apply_palette_char(c)` → `canvas.apply_char(c)`；`_on_palette_insert_clicked` 同步 `canvas.insert_mode`；`_on_insert_mode_changed` 反向更新 `palette_toggle` 与动作 checked；`_group_selection`/`_ungroup_selection` 复用原分组逻辑；`_update_actions` 中 `palette_enabled = has_rows and not _inline_editing`，`palette_group_button` 同此，`palette_ungroup_button` 还需 `canvas.selected_group_span() is not None`。
- **上下文剪贴板**：`_has_cell_selection()` = `canvas.selection is not None and not canvas.row_selection_rows and canvas.selected_cells()`；`_copy_selection`（`row_copy` = Ctrl+C）：有单元格选区 → `_copy_cells()`（`cell_text()` 写入系统剪贴板），否则 `_copy_rows()`（`doc.clipboard_payload(rows)` = `{"signal": [...]}`，完整保留分组）；`_paste_selection`（`row_paste` = Ctrl+V）：有单元格选区且剪贴板文本非 `{`/`[` 开头 → `_paste_cells()`（`canvas.apply_wave_block`），否则 `_paste_rows()`（`doc.paste_rows`，粘贴到所选行之后；无行时末尾）。`cell_copy`/`cell_paste`（Ctrl+Shift+C/V）始终按波形块处理；`row_cut`（Ctrl+X）仍只剪切信号行。
- **主题**：`_apply_theme(name, initial=False)` 解析主题、应用 QSS/字体/图标、更新画布颜色与状态栏样式，写回 settings；`_sync_wave_skin_for_theme()` 在 `link_wave_skin_to_theme=True`（默认）时：深色主题把当前文档 `config.skin` 设为 `dark`（记录 `light_skin`），切回浅色时恢复；仅在文档原本 dirty 或有路径时标记 dirty（避免新文档无端变脏）。
- **导出**：`_export_png` 用 `pixmap_for_document(doc, zoom=2.0)`；`_export_svg` 用 `DiagramLayout(doc, zoom=1.6, skin, chrome=False, placeholder=False)` + `QSvgGenerator`；默认路径 `_export_default_path(suffix)` = `export_directory`（上次导出目录）或文件所在目录或 `last_directory`/家目录，文件名为当前文件 stem（未命名用 `waveform`）+ 后缀；成功后 `_remember_export_path(path)` 写入 `settings["export_directory"]`。
- **设置/属性对话框**：`_open_settings`（`SettingsDialog` → `settings.update` + 应用主题/语言/编辑器设置）；`_open_diagram_settings`（`DiagramSettingsDialog` → `doc.apply_diagram_settings(skin, hscale, head, foot)`，单条 undo）；`_row_properties`（`RowPropertiesDialog` → `doc.update_row`）；`_group_selection`/`_rename_group_at` 用 `QInputDialog.getText` 取名。
- **中文界面**：`self.language` 为 `"en"`/`"zh"`；`_tr(en, zh)` 用于菜单/状态/提示；对话框内 `self.t(en, zh)`（`SettingsDialog`）或局部 `t(en, zh)`（`DiagramSettingsDialog`）；`RowPropertiesDialog` 用 `language != "zh"` 分支；`retranslate_ui()` 重建菜单/工具栏/面板/标题。窗口标题由 `_update_title` 维护（`文件名 * — WaveDromGen <version>`），`_refresh_tab_titles` 刷新标签标题（脏标记 `•`）。

### 7.5 JSON 编辑器（`editor.py`）

- `CodeEditor(QPlainTextEdit)`：行号栏、当前行高亮、搜索匹配高亮、错误行波浪线、自动缩进、括号/引号输入辅助、查找/替换、`format_text`（`json.dumps` 重排，保留所有解析出的字段/分组/未知字段）。
- `JsonPanel`：`set_text`/`text`/`mark_synced`/`set_error`/`set_live`/`flush_pending`；`contentChanged` 经 300ms 防抖；`applyRequested`（Ctrl+Enter）；`set_theme`；`focus_wave(rows, char_start, char_end)` 委托 `editor.focus_wave_rows`。
- `wave_value_ranges()`：正则 `_WAVE_VALUE_RE = r'"wave"\s*:\s*"((?:\\.|[^"\\])*)"'` 收集所有 wave 值在文本中的位置（按文档 revision 缓存）；第 N 个范围对应第 N 条信号行（`dump_dict` 输出的每条 SignalRow 都含 `wave` 键，组名不产生 wave 键）。
- `focus_wave_rows(rows, char_start=-1, char_end=-1)`：对每个行索引计算 wave 值范围；`char_start<0` 取整个 wave 值，否则取 `[char_start, char_end+1)` 子串；用 `QTextEditExtraSelection` 以主题 `selection` 颜色高亮每个范围（**不**设置主文本选区，光标为位于首个范围起点的折叠光标，`centerCursor()` 滚动）。因此多行选中时只高亮各 `wave` 字符串，不选中中间 JSON；`_on_cursor_moved` 把这些额外选区并入 `setExtraSelections`。
- `clear_wave_focus()`：在编辑器文本变化/`set_text` 时清除高亮，避免偏移失效。

### 7.6 快捷键（`shortcuts.py`）

- `ActionDef(id, label, label_zh, category, default, description, scope)`；`CATEGORY_ORDER`/`CATEGORY_ZH`；`ACTIONS` 共 72 项，覆盖 File/Edit/Signal/View/Tools 等。
- `ShortcutRegistry`：`resolve(mapping)`（未指定用默认，显式 `[]` 表示禁用，最多两个序列）、`defaults()`、`conflicts(mapping)`、`normalize_sequence`；`apply_to_actions()` 写回 QAction。用户映射保存在 `settings["shortcuts"]`，`SettingsDialog` 快捷键页可改/恢复默认/重置单项/冲突提示。
- 关键默认快捷键：`Ctrl+N/O/S/Shift+S`、`Ctrl+Z`/`Ctrl+Shift+Z`/`Ctrl+Y`、`Ctrl+C/V/X`（画布上下文）、`Ctrl+Shift+C/V`（强制单元格）、`Ctrl+D` 克隆、`Insert`/`Ctrl+Insert`/`Ctrl+Return`（新建并编辑名称）、`Ctrl+G`/`Ctrl+Shift+G`、`Del`（删除周期）、`Shift+Del`（清为 `.`）、`Ctrl+Shift+←/→`（插入周期）、`Ctrl+Shift+P`（信号属性）、`Ctrl+Alt+G`（波形图设置）、`Ctrl+,`（首选项）、`Ctrl+Tab`/`Ctrl+Shift+Tab`/`Ctrl+W`（标签）、`Ctrl+1..4`（视图模式）、`Ctrl+Shift+T`（主题）、`F1`（帮助）。
- 范围：`scope == "canvas"` 的动作绑定在画布的 `WidgetWithChildrenShortcut` 上下文；`"app"` 在窗口级。

### 7.7 主题与本地化（`theme.py` / `dialogs.py`）

- `Theme` 数据类（`LIGHT`/`DARK`）：背景、表面、边框、文字、强调色、selection、编辑器配色等；`resolve_theme("light"|"dark"|"auto")`；`build_stylesheet(theme)` 生成全局 QSS，并动态生成 `QToolButton#PaletteButton[paletteClass="level|bus|clock|special"]` 的配色规则（浅/深主题各一套）和 `QLabel#PaletteLabel`。
- 字体：`ui_font()`（Segoe UI）、`mono_font()`（Cascadia Mono/Consolas 回退）、`ensure_fonts()` 在字体缺失的 Windows 环境注册系统字体。
- 对话框中文：`SettingsDialog.t(en, zh)`（常规页、快捷键页所有标签/占位符/提示/按钮/主题选项）、`DiagramSettingsDialog` 局部 `t()`、`RowPropertiesDialog` 分支；`retranslate_ui` 同步面板提示。

---

## 8. 测试与质量保障

- 命令：
  ```bash
  QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -v
  python -m ruff check WaveDromGen tests main.py package2exe.py
  ```
- 测试构成（共 **80** 个）：
  - `tests/test_core.py`（34）：`RenderPortTests`（brick/相位/gaps/data/lane_layout/sanitize）、`ModelTests`（默认文档、未知字段往返、行操作、历史、JSON5、选区、时钟伸缩、单元格增删、分组/取消分组、剪贴板分组、数组 data、块粘贴、多行插入等）、`CompatibilityTests`、`SettingsTests`（settings 持久化、快捷键默认/冲突/禁用）。
  - `tests/test_gui.py`（46）：`GuiTestBase`（离屏 QApplication、临时 Settings、`MainWindow`、120ms 事件等待、`tearDown` 打补丁 `win._maybe_save = lambda...` 并标记所有 tab 已保存以避免模态保存框）、`InlineEditingTests`、`CanvasEditingTests`、`RowOperationTests`、`LiveJsonTests`、`ExportTests`、`FileTests`、`SettingsAndThemeTests`、`ThemeAndTabTests`、`WaveCompatibilityTests`、`CycleEditingTests`、`WaveEditingV22Tests`（空白行不填充、分组名不遮挡、`.` 扩展、自动前进、面板按钮/分组、中键多行插入、插入光标、多行仅高亮 wave 字符串、上下文 Ctrl+C/V、中文对话框等）。
- 写 GUI 测试注意：
  - 任何会弹出 `QMessageBox`/`QInputDialog`/`QFileDialog` 的路径都要打桩或避免触发，否则离屏测试会挂起；
  - `QTest.mouseClick/mouseMove` 的坐标用 `canvas._layout.rows[i].slot_top`、`char_x(col)`、`groups[i].x` 等布局值计算；
  - `QApplication.clipboard()` 在测试间共享，需显式设置文本；
  - `tests` 目录在无 `QT_QPA_PLATFORM` 时 `tests/test_gui.py` 顶部会 `os.environ.setdefault("QT_QPA_PLATFORM","offscreen")`。
- CI（`.github/workflows/tests.yml`）：
  - `test` job：`windows-latest`、Python 3.12、`QT_QPA_PLATFORM=offscreen`、安装 `requirements.txt`、`python -m unittest discover -s tests -v`；
  - `lint` job：`ubuntu-latest`、`ruff check WaveDromGen --select E,F,W --ignore E501`（本地验证时把 `tests`/`main.py`/`package2exe.py` 也纳入检查）。
- 最近一次本地验证：2026-10-31（v2.3.0 提交后）与 2026-12-26 复验均为 **80 tests OK**（约 97–103 秒）；`ruff` 全部通过；CI 两次 push 运行均 success。

---

## 9. 发布流程（维护者手册）

1. **准备代码**：实现/修复后更新 `CHANGELOG.md`（新版本段落）、`README.md`/`README_cn.md`（如功能/截图变化）、并把版本号同步改到：
   - `WaveDromGen/__init__.py` 的 `__version__`
   - `pyproject.toml` 的 `[project] version`
2. **本地验证**：`ruff check ...`、完整 unittest 套件（见第 8 节）；必要时手动启动 `python main.py examples/groups.json` 检查界面、面板配色、中文对话框、复制粘贴。
3. **打包 exe**：`python package2exe.py`（等价于 PyInstaller 命令：
   `--noconfirm --clean --windowed --onefile --icon asset/app.ico --name WaveDromGen --add-data asset/app.ico;asset --add-data WaveDromGen/resources;WaveDromGen/resources --hidden-import PySide6.QtSvg main.py`）。
   产物：`dist/WaveDromGen.exe`（约 46.7 MB；`build/`、`dist/`、`*.spec` 均在 `.gitignore` 内）。
4. **exe 冒烟测试**：把 exe 复制到 DSH 工作区之外（例如 `Downloads\wdg_check\`）运行，带参数 `examples\groups.json`，确认窗口标题为 `groups.json — WaveDromGen <version>`、无错误对话框、能正常打开示例；验证后关闭进程并清理测试副本。
5. **提交并推送**：`git add -A && git commit -m "..."`（使用本机 git 身份），`git tag -a vX.Y.Z -m "WaveDromGen vX.Y.Z"`，然后推送 `main` 与标签。远程 `origin` 是 SSH URL；在无 SSH key 的环境可用 HTTPS + 临时 token（**从环境变量读取，不要写进 remote URL 或仓库**）：
   ```bash
   # 示例：token 从环境变量 GH_TOKEN 读取，不落盘
   git push "https://x-access-token:${GH_TOKEN}@github.com/Nymph-K/wavedromgen.git" main
   git push "https://x-access-token:${GH_TOKEN}@github.com/Nymph-K/wavedromgen.git" vX.Y.Z
   ```
6. **创建 GitHub Release**（REST API；`GH_TOKEN` 从环境变量读取，需 repo 的 releases 权限）：
   - `POST https://api.github.com/repos/Nymph-K/wavedromgen/releases`，body：`tag_name`、`name`、`body`（发布说明）、`draft:false`、`prerelease:false`；
   - 上传附件：`POST https://uploads.github.com/repos/Nymph-K/wavedromgen/releases/{release_id}/assets?name=WaveDromGen.exe`，`Content-Type: application/octet-stream`，`--data-binary @dist/WaveDromGen.exe`；
   - 核对附件 `size` 和 `browser_download_url` 下载后的 SHA-256 与本地 `dist/WaveDromGen.exe` 一致；
   - 可在上一个版本的 Release 说明顶部加“superseded by vX.Y.Z”的链接（保留旧附件）。
7. **观察 CI**：`GET https://api.github.com/repos/Nymph-K/wavedromgen/actions/runs?head_sha=<commit>` 确认 main 与 tag 触发的 `tests` 工作流均完成且 `conclusion=success`。
8. **发布说明模板**：参考 `CHANGELOG.md` 对应版本段落（Added / Changed / Fixed + Install 说明 + 下载 `WaveDromGen.exe`）。

> 历史发布记录：v2.0.0 提供 portable zip + SHA256SUMS；v2.1.0 起发布单文件 `WaveDromGen.exe`；v2.3.0 为当前最新（`WaveDromGen` 包约 1.16 万行 Python，含测试约 1.3 万行；exe 约 46.7 MB 为 PySide6 onefile 正常体积）。

---

## 10. 已知限制、环境注意事项与安全提醒

### 已知功能限制

- **WaveDrom JavaScript 代码输入（教程 Step 9，如函数/表达式生成 WaveJSON）不执行**；本工具处理的是 JSON/JSON5 对象形式的 WaveJSON（`signal`/`edge`/`config`/`head`/`foot` 等）。
- **JSON5 注释/宽松语法** 可用于编辑，但保存/格式化输出为规范 JSON，注释不保留。
- **head/foot 的 JSONML 富文本**（`tspan` 的 class 样式等）在文档中完整保留，但渲染时只显示纯文本，不还原彩色/字号样式。
- **编辑器多行高亮**是 `ExtraSelection` 视觉高亮（只高亮 wave 字符串），不是多光标/多范围原生选区；编辑器内 Ctrl+C 复制的是主光标选区。
- **分组**：加载时为空的分组（`Group.preserve_empty`）不会被自动裁剪；通过删除行变为空的分组会被 `_prune_groups` 移除。分组名很长且分组只有一行时，旋转文字可超出括号高度（按 WaveDrom 的绘制习惯，只对超长名称做 200px 截断）。
- **时钟自动适配默认开启**：`load_dict`/`_apply_dict` 在 `auto_extend_clocks=True` 时会立即把时钟行调整到最长非时钟行长度（因此比所有信号都长的时钟在打开时会被缩短）；可在首选项 → 行为关闭，或 `WaveDocument(auto_extend_clocks=False)`。
- **面板**在窄窗口（如最小宽度 920px）下所有按钮可能放不下，QToolBar 会折叠到右侧 `»` 扩展菜单；1400px 宽可完整显示全部按钮。
- **exe 未签名**：Windows SmartScreen 可能首次提示，选择“更多信息 → 仍要运行”。
- **exe 启动慢/自解压**：PyInstaller onefile 首次启动会解压到 `%TEMP%\_MEI*`（约 47 MB），启动数秒属正常。

### 本会话环境注意事项（DSH 沙箱）

- 在 **DSH 会话的 shell 中直接运行位于 DSH 工作区目录内的 onefile exe** 时，曾出现 `[PYI-...:ERROR] Could not create temporary directory!`（DSH 沙箱对工作区内启动的进程有限制）；把同一 exe 复制到工作区外（如 `C:\Users\Nymph\Downloads\...` 或正常资源管理器双击）即可正常启动。验证 exe 时请复制到工作区外再测。
- 本机 PowerShell 用 `Set-Content`/`Out-File` 改写含中文的 UTF-8 文件时曾因未指定编码导致乱码（`README.md`/`README_cn.md` 曾被写坏后用 git 恢复）。改文档请使用 UTF-8 工具（本仓库用 write/edit 工具或显式 UTF-8 无 BOM 写入）；不要用未指定编码的 PowerShell 重定向写结构化/多语言文件。
- Python 输出中文时若控制台为 GBK，可设置 `PYTHONIOENCODING=utf-8`。

### 安全与凭据

- 本项目开发过程中曾通过对话提供 GitHub PAT 用于推送/发布；**Token 不应出现在仓库、脚本、文档、git remote 或提交历史中**。当前仓库 `origin` 为 SSH URL，没有把 Token 写入 git 配置。
- **交接后建议立即轮换该 PAT**（GitHub → Settings → Developer settings → Personal access tokens），后续使用 `gh auth login`、SSH key 或环境变量注入（`GH_TOKEN`/`GITHUB_TOKEN`）。
- 不要在 Release 说明、日志、CI 输出中打印 token 或含 token 的 URL。
- 删除/覆盖 DSH 工作区外的文件需用户同意（本次测试副本均为会话内创建并已清理）。

---

## 11. 常见维护入口（改哪儿）

| 想做的事 | 位置 |
|---|---|
| 新增/调整波形面板按钮或分组 | `app.py`: `PALETTE_GROUPS`、`_WAVE_TOOLTIPS`、`_palette_button`、`_populate_palette`；配色 `theme.py` 的 `palette_colors` 与 `palette_qss` |
| 新增动作 / 默认快捷键 | `shortcuts.py`: `ACTIONS`；`app.py`: `_create_menus`、`_dispatch`、`_icon_for_action`、`_update_actions`（如需工具栏/面板按钮） |
| 新增设置项 | `settings.py`: `DEFAULTS`；`dialogs.py`: `SettingsDialog` 控件 + `values()`（中英文文案）；`app.py`: `_open_settings` 应用 |
| 新增/修改渲染几何 | `layout.py`（几何/命中/分组布局）、`renderer.py`（绘制）、`wavedrom_render.py`（brick 算法） |
| 新增画布交互 / 编辑命令 | `waveview.py`: `mousePressEvent`/`mouseMoveEvent`/`mouseReleaseEvent`/`keyPressEvent`、`_type_wave_char`、`_insert_at_cursor`、`_delete_at_cursor`、`insert_cycles`、`apply_wave_block` 等；文档级修改在 `model.py` |
| 修改 JSON 同步/高亮行为 | `app.py`: `_apply_editor_text`、`_sync_editor_from_doc`、`_on_wave_focus`、`_sync_editor_wave_focus`；`editor.py`: `focus_wave_rows`、`wave_value_ranges`、`JsonPanel.focus_wave` |
| 修改复制/粘贴逻辑 | `app.py`: `_has_cell_selection`、`_copy_selection`、`_paste_selection`、`_copy_cells`、`_paste_cells`、`_copy_rows`、`_paste_rows`、`_cut_rows`；`waveview.py`: `cell_text`、`apply_wave_block`；`model.py`: `clipboard_payload`、`paste_rows`、`apply_wave_block`、`_normalise_clipboard_nodes` |
| 新增语言文案/中文翻译 | `app.py`: `_tr`、`_update_action_texts`、`_populate_palette`；`shortcuts.py`: `label`/`label_zh`/`CATEGORY_ZH`；`dialogs.py`: `SettingsDialog.t`、`DiagramSettingsDialog` 局部 `t`、`RowPropertiesDialog` 分支、帮助 HTML |
| 新增示例 / 文档截图 | `examples/*.json`、`asset/md/*.png`、`README.md`/`README_cn.md` 对应小节 |
| 新增测试 | `tests/test_core.py`（模型/渲染，无需 QApplication）、`tests/test_gui.py`（继承 `GuiTestBase`，用离屏 `QTest`） |
| 升级版本 / 发布 | 第 9 节流程；`CHANGELOG.md`、`WaveDromGen/__init__.py`、`pyproject.toml`、`package2exe.py` |

---

## 12. 交接检查清单

- [ ] `git clone` 仓库并确认 `main` 在 `e3682ac`（v2.3.0）或更新提交；工作区干净。
- [ ] 安装 `requirements.txt`，运行 `python main.py examples/groups.json` 验证界面/分组/面板/中文设置。
- [ ] 运行 `QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -v`，确认 80 个测试通过；运行 ruff。
- [ ] 打开 Releases 页面确认 v2.3.0 的 `WaveDromGen.exe` 可下载并核对 SHA-256。
- [ ] 确认 GitHub 仓库写权限/Release 权限；**轮换此前对话中出现的 PAT**，改用环境变量或 `gh auth login`。
- [ ] 通读 `README.md`/`README_cn.md`/`CHANGELOG.md` 与本文件，了解第 10 节限制（尤其是 DSH 沙箱下 exe 需复制到工作区外测试、UTF-8 编码注意事项）。
- [ ] 若继续开发：按第 9 节流程发布新版本，并同步更新 README 截图与 `HANDOFF.md`。

---

## 13. 致谢与许可

- 原项目 WaveDromGen：Henson / blueyesess 及贡献者 — <https://github.com/blueyesess/wavedromgen>
- WaveDrom 几何与皮肤符号：Aliaksei Chapyzhenka 及贡献者（MIT）— <https://github.com/wavedrom/wavedrom>
- PySide6（LGPLv3）、json5（MIT）、PyInstaller（GPLv2 附打包例外，仅构建期使用）
- 本项目代码以 MIT 许可发布，详见 [LICENSE](LICENSE) 与 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
