# QQ 企鹅桌宠 · 说明

一只纯 Python 标准库实现的 Windows 桌面宠物，透明置顶、可拖动，头顶气泡显示 WorkBuddy 积分消耗与账户总积分。

## 特性

- 透明色键窗口 + 置顶，鼠标左键拖动移动位置
- 积分气泡：已消耗（累计）、总积分（余额）、今日消耗与会话数
- 4 组随机动画：待机 / 冰面钓鱼（5 种钓获物）/ 举金币「你冲Q币吗」/ 企鹅特工队合体出场
- 右键菜单可切换动画、开关随机/置顶、输入或更新总积分、退出

## 目录结构

```
qq-penguin-deskpet/
├── SKILL.md                  # 技能定义与 AI 调用指引
├── _icon.png                 # 技能图标 96×96
├── LICENSE                   # MIT 许可证
├── scripts/
│   ├── pet_tk.py             # 主程序（tkinter，零第三方依赖）
│   └── 启动桌宠.bat           # Windows 无黑框启动器
└── references/
    └── README.md             # 本说明
```

## 数据与隐私

- **积分消耗**：只读本地 WorkBuddy 数据库 `~/.workbuddy/workbuddy.db` 的 `session_usage.credit_json`，不联网、不上传。
- **总积分余额**：属于服务端账户数据，本地无缓存，需用户通过右键菜单手动填写一次，保存在 `pet_config.json`。
- 程序不采集、不发送任何用户数据。

## 环境

- Windows + Python 3.8~3.13（需含 tkinter）
- 启动方式：双击 `scripts/启动桌宠.bat`，或 `pythonw scripts/pet_tk.py`

## 已知限制

- 不支持 macOS / Linux（透明色键与置顶行为依赖 Windows）。
- 余额不能自动读取服务端，需手动填一次。
- 若无 WorkBuddy 数据库，消耗数据显示为 `--`。
