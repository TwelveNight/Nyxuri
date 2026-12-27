# 本地桌面适配

当前登录界面的显示名为 **Nyxuri · Niri**，内部 ID 仍为 `nyxuri`；
Shell 仍是 Noctalia，不因显示名整理而更换。完整的八套 profile 清单、
隔离边界与维护入口见 `~/.local/lib/desktop-profiles/README.md`。
下方早期适配记录中的旧登录名不再作为当前菜单名称。

## 2026-10-19：会话入口选择配置

配置实体统一位于 `~/.config/desktop-profiles/nyxuri/{niri,noctalia,kitty-nyxuri}`。
GDM 的 Nyxuri 登录项执行 `desktop-profile run nyxuri`，在 compositor 启动前
选择 `~/.config/niri`，再调用原有 session.py 和独立用户服务。
Noctalia 5 使用标准 `~/.config/noctalia`，个人适配不再批量改写上游配置路径。
GUI 状态仍为 `~/.local/state/nyxuri-desktop/noctalia`，保留现有设置；
其中本地插件来源同步改为标准配置路径。`effects.kdl` 及护眼脚本使用配置内部
相对链接，切换桌面后仍指向 Nyxuri 自身的效果文件。

管理器由 chezmoi 的 `dot_local/lib/desktop-profiles` 管理，使用方法见
`~/.local/lib/desktop-profiles/README.md`。活动软链接只连接已安装的配置实体，
不连接仓库源码。chezmoi 管理 iNiR/Hyprland 的实体目录，不管理活动链接。
本次不迁移 shell 类型，不改 compositor/GPU/输入法/剪贴板/壁纸的行为。

个人源码固定在 `~/Template/github/niri-dots/Nyxuri-personal` 的个人分支工作树；
原 `Nyxuri` 工作树继续用于 main。`~/.local/bin/nyxuri` 指向个人工作树，
不会随 main 工作树切换分支而改变。

```sh
nyxuri install --plan
desktop-profile path nyxuri niri
desktop-profile maintain nyxuri -- nyxuri install --plan
```

实际部署始终写入 Nyxuri 的配置实体。预设、快照、回滚等上游配置操作同样
使用该实体及其私有管理目录，避免原子替换活动链接。主题同步仍更新当前会话
的标准配置和共享 GTK/Qt 应用设置。安装器不选择或重启另一个桌面。
新机器须先安装 desktop-profile 管理器和登录入口。

个人适配已合入 plugins/forms 架构（上游 `fcfb8744`）。更新器 fetch 后检查
`plugins/niri`、`plugins/noctalia` 与 forms API，缺少契约时在 merge 前停止。
只准备 niri、noctalia、kitty-nyxuri 三个插件，不启用上游自研 Shell。

2026-12-27 从上游 `b5a9bc10` 选取 Niri 布局、护眼色温校验、scratchpad 参数解析、
Orbit 和壁纸目录读取的更新。已安装的 layout.kdl 保持原样，可选 compact 或 expressive。
保留个人 Niri 脚本目录、Noctalia 工具路径与旧 Orbit 入口兼容，未合并上游 Shell 切换逻辑。

当前 profile 的本地更新使用 `nyxuri update --local`，或自动化使用
`nyxuri update --local --yes`。它用新进程运行个人安装器，不 fetch、不 merge、
不选择其他桌面的活动链接；使用前须独立审阅源码与部署清单。
远程策略 `remote-panel__custom__.kdl` 及加载它的 `__custom__.kdl` 随原子部署保留。
`snapshot`、`list`、`use`、`rollback`、`uninstall` 只发现三个个人插件；旧
`backup`/`preset`/`restore` 别名已由上游移除。禁止个人入口的 on/off/add/remove。
注册前同样隔离配置、forms、state/data/cache，具体根见文末当前契约。

以下为此前的适配记录；其中独立配置目录和入口路径已由本节取代。

`night/personal-overlay` 保留 Hyprland + ii 和现有 iNiR，另加一个
**Nyxuri (niri + Noctalia)** 登录项。Nyxuri、iNiR／Hyprland 共用 skwd-wall，Noctalia 保留私有取色与预览。

## 安装

先准备 `niri`、`noctalia`、`kitty`、`mpvpaper`、`ffmpeg`、
`jq`、`inotify-tools`、`wlsunset`、`python-gobject` 和 `gtk-layer-shell`。
当前机器沿用 iNiR 已配置好的 Hyprland 会话交接、skwd 用户服务、
共享配色监听和 Niri Portal 路由。原有 Kitty 配置必须存在。

```bash
cd ~/Template/github/niri-dots/Nyxuri
./install.sh install --plan
./install.sh install
```

入口先列出变更，再确认。自动化已审阅清单后可用 `--yes`。
配置部署到 `~/.config/nyxuri-desktop/{niri,noctalia,kitty-nyxuri}`，
独立用户服务为 `nyxuri-niri.service`、`nyxuri-shell.service` 和 `nyxuri-clipboard.service`；只随 Nyxuri 登录启动。
`~/.config/niri` 和 `niri.service` 继续属于 iNiR。

同一入口支持 `./install.sh install`、`deploy` 以及兼容的 `full` / `config` 参数，
它们都使用相同的个人部署范围。安装成功后自动重载用户服务并注册 GDM 登录项，
不会启动当前桌面之外的会话。登录项已匹配时不需要 sudo；需要新增或更新时，
在确认清单后、写入任何配置前验证 sudo 权限，非交互运行使用 `sudo -n`。
成功后沿用官方规则让 `~/.local/bin/nyxuri` 指向本仓库入口。
运行 `nyxuri` 打开快捷管理菜单；部署请用 `nyxuri install`。上游同步范围见下节。

注销后选择 Nyxuri。不要在当前图形会话中手动启动它的 Niri 服务。
此前的 `personal/install.py` 曾部署到公共 Niri 目录；新版不会搬迁或删除
旧文件，现有 iNiR 原样保留。旧的 `nyxuri/personal-mode` 标记也保留。

## 更新

当前个人分支保留 `configs/` 和个人部署入口，未迁移上游 KM 单元架构。
已人工筛选合入的修复见 [上游选择性合入记录](../llms-wiki/archive/personal-upstream-20261019.md)。
部署这次已审阅的源码使用：

```bash
./install.sh install --plan
./install.sh install
```

`./install.sh update`／`nyxuri update` **仍是全量合并**，不会遵循上述筛选清单；
暂不要用它部署本次更新，以免把尚未适配的架构迁移一并带入。
该入口要求干净的个人分支和官方 `origin`。它 fetch 官方 `main`，merge 到
`night/personal-overlay`，然后用新进程运行 `./install.sh install`，再列清单确认。
不 push，不丢弃本地提交。完整上游基线仍为 `ebafe03`，其后为选择性回移，并非全量追平。
遇到冲突立即停止，解决冲突并完成 Git 合并后，
重新运行 `./install.sh install`。只更新源码可用 `--no-deploy`，已审阅的自动化可用 `--yes`。
本仓库的 `nyxuri install/update` 也会进入个人部署；其他仓库、官方远程安装和系统包
仍使用各自入口，不会因为本机的安装标记切换到个人适配。

`install.sh` 保留官方的 Python 版本检查、隔离启动和源码完整性校验，只在目标源码
包含 `personal/entry.py` 时交接给个人命令入口。首次克隆无需已有安装标记。
`doctor`、`test`、`pkg` 等其他显式命令仍交给官方 CLI；直接运行 Python 引擎不会经过此交接。
`personal/install.py` 保留为底层文件部署工具，测试可独立调用它，不会注册系统登录项。

个人入口从最新 `configs/` 制作临时副本，只替换私有路径和壁纸接口，再调用
官方原子部署、模板渲染和素材补齐。没有第二份永久配置副本。
`__custom__` 文件和 manifest 的 preserve 项沿用官方规则保留。
私有预设状态在 `nyxuri-desktop/manager`，不使用现有公共 Niri 的预设记录。

## 壁纸与会话

Super+Ctrl+W 打开 skwd-wall 前端；Ctrl+Alt+T 打开 Nyxuri 自定义选择器，
后者直接请求 skwd-wall 切换并取消本次过渡。skwd 前端沿用自身过渡设置。
Noctalia 的取色、锁屏预览和私有 Kitty/Niri 模板由单向状态监听同步，不阻塞切换请求。
Noctalia 桌面绘制、壁纸 hook 和 mpvpaper 插件关闭。原生 Greeter 配色同步的默认开关与 GUI 选择保持独立；登录背景由现有 skwd 桥接自动更新，见下节。
bar 的壁纸按钮直接打开 skwd-wall 选择器；已有 bar 布局可在设置中添加 wallpaper 组件。
控制中心的壁纸预览卡片和快捷按钮仍打开 Noctalia 选择器，选图会交给 skwd 渲染。
同步回来的预览事件不再触发切图，视频也不会被缩略图覆盖。
Nyxuri 启动时先停止 II 配色监听，再把 skwd 交接到当前桌面；iNiR 同样停止 II 监听，由自身生成共享 Kitty 配色；返回 Hyprland
时由原有 helper 恢复 II 配色监听。共享服务启用关系和过渡配置不改。

Niri overview 保留 iNiR 的 0.75 缩放、工作区阴影和开合动画。skwd 的清晰壁纸随各工作区缩小，Noctalia 仅在 backdrop 绘制缓存的模糊壁纸（模糊强度 0.69、不加色罩），不启用其桌面壁纸渲染。

Noctalia 会给专用配置根变量追加 `noctalia`：`NOCTALIA_CONFIG_HOME` 使用
`~/.config/nyxuri-desktop`，不是最终应用目录。GUI 状态继续沿用
`~/.local/state/nyxuri-desktop/noctalia/noctalia/`，保留已有设置。

Kitty 继承原有设置，Nyxuri 颜色写入私有目录，Noctalia 和 Niri 键位启动终端时均使用此配置。
Noctalia 的应用启动环境也与 Niri 一致：Qt 使用 `wayland;xcb` 和 `kde` 平台主题，
读取当前 `kdeglobals` 配色；不另行指定控件样式，保留现有 Darkly 等选择。
Nyxuri 登录时先停止 II 配色监听，避免换壁纸串改共享主题；iNiR 自行取色，返回 II 后由其
原有的启动钩子恢复监听。壁纸预览、色板和缩略图缓存位于 `~/.cache/nyxuri-desktop/`。
深浅主题切换沿用上游 `nyxuri theme sync`，同步共享 GTK／Qt 应用主题；三套桌面仍共用 skwd 壁纸。
iNiR 和 II 也接入 NyxMellow 的动态 Fcitx 模板，由当前会话随壁纸取色；输入法只重载 Classic UI。Nyxuri 私有配置也显式注册三个 Fcitx 模板，切换桌面后由当前会话继续取色。
多套桌面按顺序登录；共享用户 D-Bus 不支持同一用户同时运行它们。

GDM 入口按标准 `niri-session` 的用户服务启动／关闭顺序运行，但使用独立服务。
Niri 启动前清除旧桌面显示地址与 GPU 选择变量；shell 启动前调用随适配携带的
`desktop-session.py`，验证真实 compositor IPC、PID 和 Wayland socket，
完成 systemd／D-Bus 环境交接，重启 skwd 到本会话，再启动 Noctalia 与单向预览监听。
私有 shell 也清除上个桌面遗留的 GPU 变量；终端与 Noctalia 的私有路径只传给本会话子进程。
Shell 单元验证 `org.kde.StatusNotifierWatcher` 的拥有者是本次 Noctalia，且 IPC 可用后再报告就绪；
个人 XDG 应用的排序 drop-in 等待此单元，不会主动拉起它。
该 helper 来源于 iNiR 的个人适配，与现有 Hyprland watcher 共用
`$XDG_RUNTIME_DIR/inir` 的归属记录；旧 watcher 不会停止新会话。

## 与 Umbriel 共用 Greeter 背景

`personal/wallpaper.py` 随现有安装器复制到本 profile，Umbriel 的独立桥接由 `desktop-umbriel` 维护；不从任一桌面调用另一套脚本或读取另一套 GUI 状态。两边将第一个有效输出的静态图片／视频帧／Wallpaper Engine 预览原子发布到 `/var/lib/noctalia-wallpaper/<登录用户名>/background`，登录界面显示最近使用桌面的背景。该文件是内容识别的无扩展名栅格图片；不播放动态效果，清晰度取决于预览源。

一次管理员部署为 `/var/lib/noctalia-wallpaper` 创建 root:root 0755 父目录，用户名子目录为该用户:greeter 2750；背景为该用户:greeter 0640。Greeter 的管理员配置 `[appearance.wallpaper]` 指向此文件，`fill_mode="crop"`。不要放宽 `/var/lib/noctalia-greeter` 的所有权或用户 HOME 权限；运行时不执行 sudo/pkexec，缺少专用目录时不接管 Greeter。新机器需显式完成该目录和管理员配置的部署，普通用户安装器不提权代办。

桥接随所属桌面生命周期运行，不新增永久监听服务。锁屏期间延迟，解锁后自动重试；按字节去重，预览同路径更新也会跟随。共享登录管理器只支持顺序登录；不同时启动两套桌面。Noctalia 原生配色／字体同步仍遵循各 profile 的 GUI 选择，不以开启第二个桌面壁纸渲染器来同步背景。

本机系统部署／回退及测试证据见 `~/.local/state/noctalia-greeter-migration/README.md`。Niri 当前会话仅以绑定 Shell 生命周期的临时 `nyxuri-wallpaper-live.service` 接替旧桥接，注销后消失；后续登录由原 runtime 正常启动已更新脚本。

## 登录前 GPU 选择

私有 `nyxuri-niri.service` 先执行 `personal/gpu_session.py`：只有内屏时选
AMD `0000:06:00.0`；任一 sysfs 外接连接器为 `connected` 时选 NVIDIA
`0000:01:00.0`。eDP、LVDS、DSI 不算外屏，card 编号不参与策略；选中设备
缺失或 PCI/vendor 不匹配时拒绝启动，不悄悄换另一块 GPU。

`personal-gpu.kdl` 只 include 私有 `personal-gpu-session__custom__.kdl`。
wrapper 登录前生成此 fragment，并持有跨 exec 的 POSIX 进程锁（不由子应用继承）；第二个登录
实例在写入前失败，部署的 Dunder 保留机制也不会替换运行中的选择。
最终仍执行 `niri --session --config ~/.config/niri/config.kdl`，不替换主配置
或改变其它相对 include，兼容既有 clock controller 的会话路径授权。
Shell 从同次登录记录读取分支，不再独立检测外屏：AMD 分支清除 NVIDIA
PRIME/GLX/Vulkan 三变量，NVIDIA 分支保留原来的三变量值。

只在新登录时选择，没有热插拔 watcher。外屏模式接受内屏不可用；插拔屏幕后
若需换 GPU，请注销后重新登录。日志只含 PCI、renderer 和触发外屏连接器。
此策略不修改其它 profile、系统驱动、共享服务或 clock controller。
首次部署需 Nyxuri 未运行；不要在现有 Nyxuri 会话内手动重写 selector/fragment。

## 验收与撤回

三套环境的隔离范围、共享资源和最近一次验证见 [ISOLATION.md](ISOLATION.md)。

隔离测试、配置校验只能证明部署文件和调用契约。实机应按
Hyprland → Nyxuri → iNiR → Hyprland 往返登录，检查 shell、托盘、输入法、
壁纸和配色；视频壁纸也要分别确认。

若登录失败，回 GDM 选择原有 Hyprland 或 Niri，查看：

```bash
journalctl --user -b -u nyxuri-niri.service
journalctl --user -b -u skwd-walld.service
```

撤回独立入口时，在已退出 Nyxuri 的情况下删除
`/usr/share/wayland-sessions/nyxuri.desktop` 和
`~/.config/systemd/user/nyxuri-niri.service`、`nyxuri-shell.service`、`nyxuri-clipboard.service` 及个人应用
`.service.d/50-nyxuri-shell.conf`，再 `systemctl --user daemon-reload`。
私有配置可留作备份；保留共享 skwd 服务及 iNiR 的全部文件。

本次兼容验证使用官方 `origin/main` 的 `ebafe03` 临时副本，未合并进当前分支；
覆盖最新部署引擎和配置校验，未启动 alpha 自研 Shell。

## 个人快捷键与自启动

`personal/binds.kdl` 从当前个人 Niri 键位迁入，部署为私有
`niri/personal-binds.kdl`。新增的 `personal/75-personal-binds.kdl` 补齐 iNiR 默认层，
部署为同名文件；顺序为上游 binds → personal-binds → 75-personal-binds → __custom__。
仓库中的个人文件随部署更新；实机临时调整仍写进更新保留的 `__custom__.kdl`。
应用、窗口、工作区、媒体和放大镜键位保持原习惯；HUD 聚焦、居中浮动、
空工作区与 tmux 使用携带的 Niri helper，不调用 iNiR 或 ii。

- Super+C / Alt+C：居中当前列；Alt+Space：Noctalia 搜索；Super+Space：Niri overview。
- Ctrl+Shift+A：切换使用 zsh 的 tmux 浮动 scratchpad，默认隐藏状态栏；Mod+Grave（反引号）：切换带状态栏的普通平铺 tmux，再按一次收起窗口并保留会话。
  普通入口不附加 `scratch`；只有 scratchpad 时新建普通会话，保留普通 tmux 状态栏。
- Super+Esc：Windows 快捷键归属切换；需另行部署个人 win 辅助层，契约见 [个人键位](../llms-wiki/dual-session.md#个人键位与自启动)。
- 搜索列表中 Ctrl+J 选择下一项，Ctrl+K 选择上一项，方向键仍可用；同样适用于 Noctalia 的其他内置列表。
- Super+R：切换列宽；Super+Ctrl+R：恢复窗口高度；Super+Ctrl+方向键：切换显示器。
- Super+方向键：移动窗口；平铺时左右移动整列、上下调整列内顺序，浮动时向对应方向移动。
- Mod+Shift+方向键：左／右减小／增大宽度，上／下减小／增大高度；每次按可用布局尺寸的 10% 调整。
- Mod+Alt+左／右：向左／右移动窗口，平铺时移动整列，不再移至其他工作区；Mod+Alt+上／下仍移动到上一／下一工作区。
- Alt+方向键：移动焦点，与 Alt+H/J/K/L 相同；到布局边缘后切换到对应方向的显示器。
- Super+Alt+K / J：将窗口移到上一／下一工作区，替代原来的 Super+Alt+H / L。
- Super+Ctrl+1–9：移动整列到工作区；Page Up/Down 组合与 Alt+Tab 沿用 iNiR；媒体键交给 Noctalia。
- Mod+Tab：Nyxuri Orbit；Mod+S：控制中心首页；Mod+A：音频设置；Mod+B：蓝牙；Mod+D：网络／Wi-Fi。Orbit 中直接输入或按 Tab 进入多引擎／AI 搜索。
- Super+X：留给应用；Super+Alt+Delete / Ctrl+Alt+Delete：电源菜单；Mod+BackSpace：锁屏；Mod+I：设置。
- Mod+Ctrl+W：skwd-wall 前端；Ctrl+Alt+T：Nyxuri 壁纸选择器；Mod+F：Firefox；Mod+E：Strata 新窗口平铺，其他应用调用的文件定位、打开／保存窗口浮动；Mod+W：居中浮动；Alt+W：浮动/平铺切换。
- Ctrl+1 / Ctrl+Alt+左键：区域截图；Super+Shift+X：[框选识别文字](../llms-wiki/dual-session.md#屏幕文字识别)；Super+Shift+A：截图标注。
- Ctrl+2：[Niri 框选截图](../llms-wiki/dual-session.md#原生框选截图与编辑)，Ctrl+C 直接复制，Space／Enter 进入 Swappy，Esc 取消；Ctrl+1 保留 Noctalia 流程。
- Ctrl+3：[全屏截图](../llms-wiki/dual-session.md#全屏截图)，直接截取当前显示器，复制到剪贴板并保存，不用 Print 键或框选。
- Ctrl+Alt+中键：[截图贴图](../llms-wiki/dual-session.md#截图贴图)，框选松手后置顶；左键拖动、滚轮缩放、右键关闭。不自动保存或改剪贴板。
- Mod+Shift+S：沿用 SekaiPop 的 Google Lens 搜图流程，选区先上传 uguu.se 临时图床，再交给 Google；图片可通过链接访问，不适合敏感内容。不改剪贴板。
- Mod+N/P：上下工作区；Alt+N/P：直接向右/左聚焦，原生切换器内仍切换窗口。
- Mod+J/K：跳到下一／上一工作区，不移动窗口，与 Mod+N/P 相同。
- Ctrl+Mod+Slash：编辑私有 Noctalia 配置；Ctrl+Mod+Alt+Slash：打开更新保留的 `__custom__.kdl`。

Noctalia 没有对应的 iNiR 十字准星、面板家族切换和搜索截图；OCR 使用个人脚本，
截图菜单键映射截图编辑；Super+Shift+R 开始／停止已安装的官方录屏插件，沿用其屏幕选择、编码与保存设置。
屏幕键盘键暂为空操作；Super+V 使用三套桌面共用的 cliphist 历史，详见下节。
`personal/startup.kdl` 启动现有的可选 `niri-zoomd`，缺失时跳过。

`personal/autostart/` 记录 1Password、Clash Verge 的 XDG 条目，安装只补齐缺失文件，
不会覆盖已有命令或重新启用用户隐藏的条目。Fcitx5 与 KDE Connect 使用系统
XDG 条目，不额外 spawn；CC Switch 继续手动启动。
输入法沿用 iNiR：Niri 与 Noctalia 的父进程都设置 `XMODIFIERS=@im=fcitx`，
原生 Wayland 应用不全局强制 GTK／Qt／SDL 输入模块。微信 Universal 根据该变量
为自身启用 Fcitx 模块。部署后重启私有 shell 和微信即可更新启动环境。
**ToDesk 在所有桌面禁止自启动**：安装会将已有 XDG 条目的 Hidden 设为 true、
X-GNOME-Autostart-enabled 设为 false，保留其他字段；缺失时安装禁用条目。
共享 XDG 选择对该用户的所有桌面生效。排序 drop-in 只有 Nyxuri shell 被安排
启动时参与等待；其他桌面不会因此启动 Nyxuri。

## 共享剪贴板

Super+V 开关 Noctalia 原生的个人共享历史面板，再按一次关闭；Esc 或点击外部也能关闭。
方向键选择、Enter 或点击条目复制，再用 Ctrl+V 粘贴。面板沿用当前 Noctalia
字体、圆角、透明度和壁纸配色，右侧预览文字或图片；翻页按钮可浏览全部历史。
它读取 iNiR、ii 使用的原生 cliphist 配置和数据库（默认 `~/.cache/cliphist/db`），
不导入、复制或清空现有历史。文字和图片都能恢复，普通文本与换行保留，
浏览器 HTML 按 iNiR 的规则转成纯文字。图片预览只放入私有运行目录，关闭面板时清理。

`nyxuri-clipboard.service` 在私有 shell 完成显示连接交接后启动，记录文字和图片，
并用 wl-clip-persist 保留应用关闭后的普通剪贴板；中键粘贴用的选区由原应用持有。退出私有 Niri 时自动停止，
只清理自己启动的进程，不停止 iNiR／ii 的监听；不 enable 到公共用户 target。
安装与更新会部署服务、脚本及个人插件，依赖 cliphist、wl-clipboard 和 wl-clip-persist，
缺失时安装预检会列出，不在安装时启动监听。

Noctalia 内置剪贴板面板使用另一份历史，个人配置将其关闭；旧历史文件保留，
不会自动合入 cliphist。共享面板插件放在私有 Noctalia 配置目录，首次按 Super+V
通过 Noctalia 自身接口添加个人 path 源并启用，保留已有插件和源；以后直接 toggle。

### 显示器与显卡

本机三套桌面共用 [NVIDIA 插电时钟策略](../llms-wiki/personal-nvidia-clock-policy.md)，
解决空闲后首次切换的升频停顿；它是独立的系统服务，不随普通桌面安装自动部署。

显示器持久设置在 `~/.config/nyxuri-desktop/niri/monitor.kdl`，安装更新会保留。
首次部署沿用当前外屏 144 Hz、内屏关闭的布局。个人显卡配置与 iNiR 一致，
由 NVIDIA 渲染 Niri，并为 Noctalia 启动的应用设置 NVIDIA 选择变量；重新登录生效。
Niri Displays 插件的调整仍只临时生效。

Super+Q 与 Alt+Q 沿用 iNiR 的 Folia 行为：隐藏主窗口到自身托盘，继续播放；托盘不可用时保留播放器。其他应用正常关闭，两键行为一致。

## 个人窗口规则

`personal/window-rules.kdl` 与 `personal/games.kdl` 沿用 iNiR 当前的应用浮动、
初始尺寸、JetBrains 辅助窗口、Hermes pet 和明日方舟规则，单独部署到私有 Niri。
不启用 iNiR 已关闭的全局透明度覆盖。浮动和初始尺寸需重新打开应用窗口才生效。
临时个人覆盖仍可写入最后加载的 `__custom__.kdl`，安装更新会保留它。

Super+/ 打开社区 Keybind Cheatsheet 的可搜索快捷键面板，读取本桌面的私有 Niri 配置。
插件中的 SUPER／MOD 修饰键标签统一显示为 Mod；仅调整显示名称，不改按键语义。
新安装首次需在 Noctalia 插件设置中启用 `kenn/keybind-cheatsheet`；
更新键位后可执行 `noctalia msg plugin kenn/keybind-cheatsheet:data all refresh` 刷新缓存。

GTK3／GTK4 的动态模板在个人配置中显式启用，读取私有 Noctalia 素材。
命名 GTK3 主题、GTK4 共享 CSS 和首次迁移后的应用重开要求见[个人配色契约](../llms-wiki/personal-appearance.md#gtk3-命名主题与热重载)。


## units 上游与更新

2026-10-19 个人分支已完整合入上游 units 架构；继续运行现有 Noctalia，
个人模板仍输出到该 profile。永久 CLI 入口为 `nyxuri/launcher.sh`，
旧本地 `install.sh` 调用保持兼容。新增个人单元 `units/kitty-nyxuri`。
普通 update 进入 desktop-update；--local 只部署，--no-deploy 只合并。
源码、验证和 live 更新流程见 iNiR 的 scripts/personal/DESKTOP-UPDATES.md。

个人 profile 的 snapshot/preset/rollback 只发现准备后的三个个人单元，
不枚举上游其它全局生活区。个人配置整体通过 install/update 部署，
不透传上游 on/off 的单元移除操作。

## 2026-10-20：统一上游检查与冲突通知

`nyxuri update --check` / `desktop-update check nyxuri` 会 fetch 官方 main，
只报告上游新提交，允许保留未提交工作。普通 `nyxuri update` 通过共享
工具合并到 night/personal-overlay，通过验证后备份并部署个人 profile。
冲突时保留 Git 现场、停止 live 更新，并在终端和桌面通知中提示打开 AI
修复并 git commit；之后再次 `nyxuri update`。不会自动解决或提交冲突。
`--no-deploy` 只合并验证，`--local` 沿用本地部署语义；不会选择或重启别的桌面。
共享工具安装：在 iNiR 源码运行 `bash scripts/personal/install-desktop-update.sh`。
共享的 `desktop-update-check.timer` 每六小时 fetch/check 已注册桌面，
发现新的上游提交时通知；不调用配置安装器，不重启 Noctalia/Niri。

## 当前 plugins/forms 与外置翻译契约

- 准备源码：`plugins/{niri,noctalia,kitty-nyxuri}`；每次状态命令使用相同的个人
  源码准备流程，不发现 `shell.*` 或其它上游插件。`use` 仅接受这三个插件 ID。
  个人 Kitty/Noctalia overlay 在准备阶段展开 HOME，使整型 `use` 与 install 一致，
  不把 `/home/user` 占位符重新部署到活动配置。
- 配置：`~/.config/desktop-profiles/nyxuri`；forms：其下 `nyxuri/forms`。
  管理 state/data/cache 分别为 `~/.local/{state,share}/nyxuri-desktop/manager`
  和 `~/.cache/nyxuri-desktop/manager`。安装锁也使用该 state 根。
- 旧 `profile/manager`（包括 symlink）存在时拒绝操作，不自动搬迁或丢弃用户预设。
  必须先备份并明确迁移。
- Orbit Translate 由上游外置到 `WALKERKILLER/orbit-translate`。个人部署不联网
  安装它、不复制已删旧项目；manifest 显式保留已安装的 `tools/orbit-translate.py`
  和 `tools/orbit_translate/`（包括个人 provider 修复）。首次安装缺失时需用户另行
  审阅外部工具，而不是悄悄补装新依赖。
- settings 通过现有、仅适用于 settings 的 `--config` 参数读取
  `~/.config/noctalia/tools/orbit-translate__custom__.toml`；popup 沿用配置发现，
  只为该子进程将 `XDG_CONFIG_HOME` 固定为 `$HOME/.config`，兼容已安装的个人
  config 适配和新版外置工具。custom TOML 遵循 dunder 保留协议。
- 个人 CLI 的 forms/snapshot/rollback 不选择 canonical 链接、不重启桌面。
  GTK/theme 命令仍具有原先明确的共享应用主题副作用，不属于隔离部署测试步骤。
