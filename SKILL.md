---
name: qq-penguin-deskpet
description: 在 Windows 桌面上启动一只 QQ 企鹅桌宠，透明置顶、可拖动，头顶气泡显示 WorkBuddy 积分消耗与账户总积分，并随机播放待机、冰面钓鱼（5 种钓获物）、举金币问「你冲Q币吗」、马达加斯加企鹅合体出场等动画。当用户要求「安装/启动桌宠」「显示积分消耗的桌面宠物」「QQ企鹅桌宠」或希望有个桌面挂件实时看积分时使用本技能。仅支持 Windows。
---

# QQ 企鹅桌宠（Windows）

一只透明置顶、可拖动的 QQ 企鹅桌面挂件，头顶气泡实时显示 WorkBuddy 的积分消耗与账户总积分，随机播放 4 组动画。纯 Python 标准库（tkinter）实现，无需第三方依赖。

## 能力

- **透明置顶**：无边框分层风格窗口，始终显示在其他窗口上方，可右键切换置顶开关
- **积分气泡**：显示「已消耗 / 总积分 / 今日消耗 · 会话数」。消耗数据来自本地 WorkBuddy 数据库 `session_usage.credit_json`，每 3 秒刷新
- **4 组动画**（默认随机播放）：
  1. 待机（呼吸起伏 + 眨眼）
  2. 冰面钓鱼 —— 随机钓上小鱼/大鱼/鲸鱼/宝箱/水草（概率递减），跃出冰洞并提示「钓到XX！」
  3. 右手举金币问「你冲Q币吗？」
  4. 马达加斯加企鹅合体出场（4 只叠罗汉 + 闪光 + 「企鹅特工队，集结！」）
- **右键菜单**：切换动画 / 随机播放开关 / 置顶开关 / 输入总积分 / 从剪贴板更新总积分 / 重置 / 退出
- **积分来源**：余额是服务端数据，本地无法自动读取，需通过右键「输入总积分…」手动填写一次，之后保存在配置文件里

## 环境要求

- **仅 Windows**
- **Python 3（3.8+），且安装时必须勾选 tkinter**（默认勾选）。测试过 3.12/3.13
- 检查 tkinter：`python -c "import tkinter; print(tkinter.TkVersion)"`，能打印版本号即可

## 安装与启动

1. 确认系统有带 tkinter 的 Python 3（见上）。
2. 双击 `scripts/启动桌宠.bat` 即可启动（自动查找 pythonw，无黑框）。
   或直接命令行运行：`pythonw scripts/pet_tk.py`。
3. 企鹅出现在屏幕右侧；用鼠标左键拖动可移动位置，右键弹出菜单。

### 可选环境变量

| 变量 | 作用 | 默认值 |
|---|---|---|
| `PET_BALANCE` | 初始/重置总积分 | `0`（启动后在菜单里填） |
| `PET_CONFIG` | 余额配置文件路径 | 脚本同目录 `pet_config.json` |
| `WORKBUDDY_DB` | 积分消耗数据库路径 | `~/.workbuddy/workbuddy.db` |
| `PET_X` / `PET_Y` | 窗口初始坐标 | 屏幕右侧 / 距顶 120 |

## 给 AI 的调用指引

当用户要求安装或启动桌宠时，按以下步骤操作：

1. 检测环境：`where pythonw` 及 `python -c "import tkinter"`。若无 Python/tkinter，提示用户先安装 Python 3 并勾选 tcl/tk。
2. 确认本技能目录 `scripts/` 下有 `pet_tk.py` 和 `启动桌宠.bat`。
3. 启动：`start "" "pythonw完整路径" "scripts/pet_tk.py 的绝对路径"`；或直接运行 bat。
   - 若要指定余额，用 `PET_BALANCE` 环境变量或在启动后引导用户右键填写。
4. 验证：用任务列表确认 `pythonw.exe` 进程存在；如需截图确认，抓取屏幕右侧区域。
5. 若启动失败，检查 `scripts/crash_tk.log`（若有）与 Python/tkinter 环境。

注意：本技能不包含 WorkBuddy 服务端接口，无法自动读取账户余额；总积分需用户手动填一次。消耗数据依赖本机 WorkBuddy 数据库，数据库不存在时气泡显示「--」。

## 常见问题

- **看不到企鹅**：确认用的是 `pythonw.exe`（无黑框）且 tkinter 可用；检查是否被其他全屏程序遮挡。
- **一拖动就消失 / 黑框**：不要用 `python` 直接跑（会带控制台）；改用 bat 或 `pythonw.exe`。
- **积分一直 0**：本机没有 WorkBuddy 数据库或 `session_usage` 表无 `credit_json`，属正常；总积分用右键菜单填写。
- **想关掉**：右键菜单 → 退出，或结束 `pythonw.exe` 进程。
