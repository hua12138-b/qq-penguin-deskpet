# QQ 企鹅桌宠 · 积分可视化挂件

一只常驻 Windows 桌面的 QQ 企鹅挂件：**透明置顶、可拖动**，头顶气泡实时显示 WorkBuddy 积分消耗，随机播放 4 组动画。纯 Python 标准库实现，**零第三方依赖、不联网**。

![封面](cover.png)

## 效果预览

| 待机 | 冰面钓鱼 |
|:---:|:---:|
| ![待机](screenshots/01-idle.png) | ![冰面钓鱼](screenshots/02-fishing.png) |

| 举金币「你冲Q币吗？」 | 企鹅特工队合体出场 |
|:---:|:---:|
| ![举金币](screenshots/03-coin.png) | ![合体出场](screenshots/04-combo.png) |

## 功能特性

- **透明置顶**：无边框透明窗口，始终悬浮在其他窗口上方，可用右键菜单关闭置顶
- **拖动**：鼠标左键按住企鹅拖动到任意位置
- **积分气泡**：显示「已消耗 / 总积分 / 今日消耗 · 会话数」
  - 已消耗：读取本地 WorkBuddy 数据库 `~/.workbuddy/workbuddy.db` 的 `session_usage.credit_json` 汇总，每 3 秒刷新
  - 总积分：服务端账户数据，本地无缓存 → 右键企鹅「输入总积分…」填一次即可，保存在 `scripts/pet_config.json`
- **4 组随机动画**（约 3 秒待机后随机切换，播完回待机）：
  1. **待机** —— 呼吸起伏、眨眼、围巾摆动
  2. **冰面钓鱼** —— 按权重随机钓获 5 种：小鱼 40% / 大鱼 25% / 鲸鱼 15% / 宝箱 12% / 水草 8%，跃出冰洞并提示「钓到XX！」
  3. **举金币** —— 右手举起一枚金币：「你冲Q币吗？」
  4. **企鹅特工队合体出场** —— 4 只企鹅叠罗汉 + 光芒 + 「企鹅特工队，集结！」（马达加斯加风格）
- **右键菜单**：切换动画 / 随机播放开关 / 置顶开关 / 输入总积分… / 从剪贴板更新总积分 / 重置总积分 / 退出

## 安装与使用

### 方式一：作为 WorkBuddy 技能导入

1. 下载本仓库（zip 或整个文件夹，内含 `SKILL.md`）。
2. 打开 WorkBuddy → 技能 → 导入技能 → 选择本文件夹 / zip。
3. 对 AI 说「启动桌宠」即可。

### 方式二：直接运行

1. 确认系统已有 **Python 3（3.8+，含 tkinter）**。
   验证：`python -c "import tkinter; print(tkinter.TkVersion)"`
2. 双击 **`scripts/启动桌宠.bat`**（自动找 pythonw，无黑框），
   或命令行：`pythonw scripts/pet_tk.py`。
3. 企鹅会出现在屏幕右侧，左键拖动、右键菜单。

### 可选环境变量

| 变量 | 作用 | 默认值 |
|---|---|---|
| `PET_BALANCE` | 初始/重置总积分 | `0`（启动后在右键菜单填写） |
| `PET_CONFIG` | 余额配置文件路径 | 脚本同目录 `pet_config.json` |
| `WORKBUDDY_DB` | 积分消耗数据库路径 | `~/.workbuddy/workbuddy.db` |
| `PET_X` / `PET_Y` | 窗口初始坐标 | 屏幕右侧 / 距顶 120 |

## 目录结构

```
qq-penguin-deskpet-github/
├── README.md               # 本说明（GitHub 主页）
├── SKILL.md                # WorkBuddy 技能定义与 AI 调用指引
├── _icon.png               # 技能图标 96×96
├── cover.png               # 横版封面
├── LICENSE                 # MIT
├── screenshots/            # 4 组动画展示图
├── scripts/
│   ├── pet_tk.py           # 主程序（tkinter + sqlite3，零第三方依赖）
│   └── 启动桌宠.bat         # Windows 无黑框启动器
└── references/
    └── README.md           # 简要说明文档
```

## 数据与隐私

- 只读本地 `~/.workbuddy/workbuddy.db`，**不联网、不上传、不采集任何数据**。
- 无网络请求、无凭证访问、无混淆代码。
- 程序只读取 `session_usage` 表的 `credit_json` 字段。

## 已知限制

- 仅支持 Windows（透明色键与置顶行为依赖 Windows）。
- 需要本机有带 tkinter 的 Python 3。
- 总积分是服务端数据，需右键手动填写一次；本地没有 WorkBuddy 数据库时消耗显示 `--`。

## License

[MIT](LICENSE)。QQ 企鹅形象版权归腾讯所有，本项目为**个人娱乐用途、非官方产品**，请勿商用。
