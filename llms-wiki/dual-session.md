# Personal desktop coexistence

此页描述 `night/personal-overlay`；操作见
[`personal/README.md`](../personal/README.md)。Hyprland + ii、iNiR 和
Nyxuri + Noctalia 使用同一用户，按顺序登录。三套桌面共用 skwd 渲染，
各自维护 shell 预览与配色。

## 部署与更新

本分支的永久 CLI 为 `nyxuri/launcher.sh`，使用 `python3 -I -S` 进入
`personal/entry.py`。本地 `install.sh` 保留兼容，转交永久 CLI；独立管道
引导沿用上游 bootstrap 校验。无参数打开个人管理菜单，install/deploy 部署个人配置，
--plan 只读，--yes 用于已审阅自动化。

`personal/install.py` 将 units 的 niri、noctalia、kitty-nyxuri 复制到临时蓝图，
再经 `_phase_atomic_deployment` 和 `_phase_render_templates` 部署到
`~/.config/desktop-profiles/nyxuri/{niri,noctalia,kitty-nyxuri}`。
主题池 units/theme 复制到 Noctalia 的 templates，输入法模板来自
units/fcitx5-rime/hooks/skin/templates，保留个人配色输出边界。
Dunder、monitor.kdl、效果状态与 manifest preserve 沿用引擎保留机制。
配置实体与仓库物理分离；标准链接由 desktop-profile 在登录前选择。

update 要求干净的个人分支与官方 origin，合并 origin/main，冲突停止。
--no-deploy 只合并源码，--local 只部署当前源码。更新后通过新进程加载引擎。
不自动 stash/reset/push。标准流程见 desktop-update 和 iNiR 的
scripts/personal/DESKTOP-UPDATES.md。个人管理状态在 profile 的 manager，
运行状态仍在 ~/.local/state/nyxuri-desktop，Noctalia 版本与原运行目录不变。

## 会话

部署 `nyxuri-niri.service`、`nyxuri-shell.service`、`nyxuri-clipboard.service` 和带目标 HOME 的
`desktop-profiles/nyxuri/nyxuri.desktop`。
标准入口在清单确认后，若 GDM 条目缺失或不同，先执行 sudo -v（非交互为 sudo -n -v）。
认证失败不部署配置。文件部署成功后执行 systemctl --user daemon-reload，再用 sudo install
注册生成的 desktop 文件到 GDM 系统目录；条目已匹配时跳过 sudo。最后沿用官方
ensure_nyxuri_symlink 注册命令链接。安装期间不启动或重启 compositor/shell。
安装部署持有官方进程锁；--plan 不获取锁或写链接。
`personal/session.py` 采用标准 Niri 用户服务生命周期，但启动独立单元，
使用私有 `--config`；它和 `niri.service` 互斥，避免启动 iNiR 的 shell。
退出经过标准 `niri-shutdown.target` 释放图形会话。

Niri 单元 Wants 私有 Shell 单元，后者 After Niri、Before XDG autostart target，
用 Type=notify，runtime 验证托盘总线拥有者 PID 是本次 Noctalia 且 IPC 可用后报告就绪；不排在 graphical-session.target
之前，避免阻塞 Noctalia 所需的 Portal。部署副本移除原 shell 和 Fcitx spawn，避免重复。

`personal/runtime.py` 先运行携带的 iNiR 个人 `desktop-session.py`，
验证 IPC 对端 PID／UID／compositor 名称和 Wayland socket，发布当前会话环境，
通过 --no-ii-theme 停止 II 配色监听，完成环境交接并重启 skwd 后启动 Noctalia。
托盘与 IPC 就绪后启动 wallpaper.py watch，只把 skwd 当前状态同步给 Noctalia。
iNiR 的 skwd-session 也传入 --no-ii-theme，自行生成共享 Kitty 配色，避免两个写入者互相覆盖。
返回 Hyprland 时原有 helper 恢复 II 配色监听；共享服务的启用链接不改。
iNiR 的 ThemeService 监听 skwd 活动壁纸变化，以 --noswitch 生成共享 Kitty 色板。
其个人应用配色偏好关闭 iRiS 的固定表面和强调色覆盖；iNiR／II 的配色流水线
各自渲染共享 NyxMellow Fcitx 模板，随后重载 Classic UI addon，不重启输入法。
Nyxuri 的 zz-personal.toml 同样显式注册三个 NyxMellow 模板；输入素材位于私有
noctalia/templates/fcitx5，输出限定为共享主题目录内的 theme.conf、panel.svg、highlight.svg。
旧 display／GPU 变量在启动 compositor 时清除，私有 shell 单元也用 UnsetEnvironment
清除旧 GPU 变量，个人 NVIDIA 三项选择由单元显式设置（见下节）。helper 的锁、pidfd watcher 和会话记录与现有
Hyprland helper 共用 `$XDG_RUNTIME_DIR/inir`，防止旧会话清理伤及新会话。
Noctalia 会在 `NOCTALIA_CONFIG_HOME`／`NOCTALIA_STATE_HOME` 后自行追加 `noctalia`。
配置根变量设为 `~/.config/desktop-profiles/nyxuri`，实际读取其 `noctalia/*.toml`。
状态根变量继续设为 `~/.local/state/nyxuri-desktop/noctalia`，实际 GUI 状态在
其 `noctalia/settings.toml`，沿用已生成的私有状态以保留用户偏好。
runtime 同时确认本次 Shell 拥有托盘总线且 IPC status 返回成功后才报告就绪，
避免初次同步抢在 IPC 前面。
runtime 同时设置 KITTY_CONFIG_DIRECTORY，确保 Noctalia 打开的终端
与 Niri 键位打开的终端一致。这些私有路径只传给本会话子进程，不导入共享用户管理器。
不改变所有应用的 XDG_CONFIG_HOME。
Qt 子进程同样与 Niri 对齐：runtime 设置 `QT_QPA_PLATFORM=wayland;xcb` 和
`QT_QPA_PLATFORMTHEME=kde`，让启动器打开的 pavucontrol-qt 等应用读取当前
`kdeglobals` 配色；不覆盖用户选择的控件样式。仅修改 Niri 的 environment
块不会影响 systemd 启动的 Noctalia。

输入法环境与 iNiR 对齐：私有 Niri 配置与 runtime 父进程都设置
`XMODIFIERS=@im=fcitx`，并移除 GTK／Qt／SDL 的全局 IM_MODULE，原生 Wayland 应用使用 text-input。
runtime 必须在调用交接子进程和启动 Noctalia 前设置自身环境；只导入 systemd／D-Bus
不会改变已运行的父进程，Noctalia 启动的应用也不会继承管理器后续的更新。
微信 Universal 的 XCB 启动脚本依据 XMODIFIERS 为微信单独设置 GTK／Qt Fcitx 模块。
验收检查 Noctalia 与微信的实际进程环境，并确认 Fcitx DebugInfo 中微信连接到输入模块；
仅配置校验或管理器变量正确不算中文输入恢复。

## 壁纸和颜色

切换深浅主题时调用上游 `nyxuri theme sync` 同步共享应用主题；
个人 hook 的永久入口寻址与验收见[个人配色](personal-appearance.md#系统深浅同步)。
三套桌面共用 skwd 壁纸，此处允许全局配色同步。
`zz-personal.toml` 再次关闭 builtin/community 配色模板，禁用输出到私有目录和
`~/.cache/nyxuri-desktop/` 缓存之外的用户模板，防止更新上游默认值重新写入公共配置。
部署副本关闭 Noctalia 桌面绘制、mpvpaper 插件；wallpaper_changed 调用个人 wallpaper.py hook。
自定义 Python 选择器的个人 backend 加载部署的 wallpaper.py，直接调用 apply，通过 skwd
Unix socket 的 wall.apply 请求切换，单次请求 no_transition=true，不改共享过渡配置。
请求失败返回非零；成功应答只代表后端接受请求，不保证画面已经显示。
wallpaper.py watch 独立同步各输出的图片或视频缩略图到 Noctalia，用于取色与锁屏预览。
Noctalia 5.4 在 `wallpaper.enabled=false` 时不再隐式跟随桌面壁纸；监听器另行
同步 `lockscreen.wallpaper`，即使各输出预览已是当前图片也会修正旧的锁屏路径。
该原生字段为全局设置，采用 skwd 返回的首个有有效预览的活动输出；视频使用静态
缩略图，没有可用图片时保留原锁屏。相同路径不重复写入，不开启第二个桌面渲染器，
不修改锁屏组件、认证或空闲策略。
锁定期间暂缓 Noctalia 的预览和锁屏路径写入，避免重载正在使用的锁屏纹理；
待处理同步每两秒检查一次锁状态，解锁后读取 skwd 最新状态补上，不要求再次换图。
没有待处理工作时只等待 skwd 事件，不持续轮询。
同步写入 Noctalia 前在私有运行目录标记该预览事件；hook 消费标记而不请求 skwd。
用户在内置面板选图时 hook 请求 skwd，指定目标输出；当前壁纸和视频预览均跳过，
运行标记最长保留 60 秒，避免过期同步事件回写渲染器。
Super+Ctrl+W 打开 skwd-wall-v2 前端，沿用其自身过渡设置；
Ctrl+Alt+T 打开 Nyxuri 自定义选择器；随机切换使用 skwd-helm random。
bar 的 wallpaper 组件左键通过 `[widget.wallpaper.actions]` 打开 `skwd-wall-v2`，
默认个人 bar 包含该组件；已有 GUI 布局保留，可在状态栏设置添加。
控制中心的大预览卡片和底部 wallpaper 快捷按钮继续打开内置面板；选图由
个人 hook 交给 skwd 渲染，Noctalia 不绘制第二层壁纸。
外部 skwd 选择器的状态变化同样由单向监听同步。

`personal/overview.kdl` 部署为私有 Niri 的 `personal-overview.kdl`，在用户
`__custom__.kdl` 前加载。仅 skwd 渲染图层使用 place-within-backdrop，
选择器和 shell 图层不匹配；overview 背景透明，缩放 0.75，保留工作区阴影与开合动画。

Kitty 基础设置仍来自原有 Kitty，颜色、Niri glow 和 Noctalia 模板路径在私有
目录；Nyxuri 会话中 II 配色监听保持停止，壁纸取色仍走私有模板。
显式深浅主题切换允许上游 theme sync 写入共享 GTK／Qt 设置，不修改 II shell 配置。
不安装 GTK/Fcitx/Fisher/Greeter。
此适配不修改共享用户服务的启用关系及已有 Portal 路由。

复制模板时同时处理绝对路径、`${XDG_CONFIG_HOME:-$HOME/.config}` 拼接路径和 Orbit
兼容 Python wrapper 的路径。私有 shell-action 直接控制 Noctalia，不读取公共
nyxuri/NyxNiri 的 active_shell 账本。Orbit、壁纸选择器与模板色板缓存使用同一私有缓存目录。
翻译配置路径在私有副本中保留 `XDG_CONFIG_HOME` 与 `nyxuri-desktop` 层；
上游路径表达式变化时部署须明确失败，不能静默回读公共翻译配置。

## 验证边界

TempEnv 测试覆盖重复部署、公共配置不变、文件保留、参数数组、更新失败和
启动顺序。隔离测试实际执行部署后的 shell／Python 工具入口，验证不会使用公共工具
或旧 shell 选择；覆盖三环境六个方向的迟到 watcher 清理，以及 II 配色停止／恢复参数。
另运行生成后的 Niri／Noctalia 配置校验及 desktop-file 校验。
真正的往返登录、shell／托盘／输入法和动态壁纸仍须实机验收；共享用户
服务不承诺同一用户多图形会话并发隔离。
媒体音量、输入法与普通应用配置仍是同一用户共享资源；
skwd 的当前壁纸状态是三套桌面共享的；Nyxuri 不写 iNiR／Hyprland 的 shell 配色配置。
切换指注销后在 GDM 选择另一登录项，不意味着保留原桌面窗口或同时运行三套 compositor。
本次审计的证据与待验项见 [personal/ISOLATION.md](../personal/ISOLATION.md)。

个人分支的完整上游基线为 `origin/main` `ebafe03`（v4.0.0-alpha.1 后）。
历史改写的冲突采用新版上游实现，保留个人入口、公共部署保护与私有配置层。
其后的兼容修复按提交回移；选入与暂缓范围见
[选择性合入记录](archive/personal-upstream-20261019.md)，不表示全量追平上游。

## 个人键位与自启动

`personal/binds.kdl`、`personal/75-personal-binds.kdl`、`personal/startup.kdl` 作为普通受仓库管理的文件复制到部署副本，
主配置在默认 binds 后、用户 __custom__ 前 include。自定义覆盖仍由 Dunder 保留，
不把个人键位内容塞进上游 binds 或仅存在实机的文件中。
75-personal-binds 在 personal-binds 之后加载，补齐 iNiR 默认层的居中、列宽、
显示器／工作区移动、原生 Alt+Tab 与媒体键；Alt+Space 通过个人 `launcher.py`
向当前 Wayland display 的 Noctalia IPC 发送 `panel-toggle launcher`。
脚本以 Python `-S` 启动，避免为一次面板请求加载完整 Noctalia 二进制及其动态库。
请求遵循 Noctalia 5.2 的纯文本协议、写端关闭和 EOF 响应；失败直接报错，不重发 toggle。
搜索界面、应用列表和排序仍由 Noctalia 管理，不添加后台轮询或定时打开面板。
`personal/noctalia-keybinds.toml` 复制为私有 Noctalia 的 `zz-personal-keybinds.toml`，
通过原生 `[keybinds]` 给 down/up 添加 Ctrl+J/Ctrl+K，保留方向键；搜索和其他
使用通用上下导航的内置列表均生效，不注册 compositor 全局键位。
部署副本移除默认 Super+X，使其可供应用使用；电源菜单改用 Super+Alt+Delete，
Ctrl+Alt+Delete 保留。仓库默认 binds 不变；个人文件随仓库部署更新，
实机覆盖写入最后加载且受 Dunder 保留的 __custom__.kdl。
`personal/binds.kdl` 将 Mod+Shift+左／右改为减小／增大窗口宽度，上／下改为减小／增大高度，
每次按可用布局尺寸的 10% 调整。Mod+Alt+左／右调用原生 move-column-left／right，
平铺时移动整列，浮动时左右移动窗口，不跨工作区；Mod+Alt+上／下仍移至上一／下一工作区。
验收需检查个人层加载后的最终动作，并用独立窗口验证尺寸变化与同工作区内的移动。
Mod+J／K 分别调用 focus-workspace-down／up，跳到下一／上一工作区，不再调整窗口顺序；
与 Mod+N／P 一样不连发。Mod+Alt+J／K 仍将窗口移至下一／上一工作区。
Ctrl+Shift+A 调用 `niri-scratch-toggle.sh kitty`，切换 `scratch` 会话的浮动终端，
个人部署副本将上游 fish 启动命令替换为 zsh，保持默认隐藏状态栏。Mod+Grave 在个人键位层覆盖上游绑定，
改为调用 `niri-actions.py tmux`，切换普通平铺 tmux 终端。窗口用独立 app-id
`nyxuri-tmux` 标识，再次触发只关闭这个前端并保留会话，不影响其他 Kitty 或 scratchpad。
普通入口排除 `scratch`，优先附加最近使用的其他会话；没有普通会话时新建，
避免把 scratchpad 的隐藏状态栏带进平铺终端。
`personal/niri_actions.py` 部署为 scripts/niri-actions.py，提供当前个人键位的稳定 ID
工作区操作、居中浮动、Hermes HUD 聚焦、tmux 和文件管理器，不依赖 INIR_* 环境。
Super+E 启动 Strata 后按新浏览窗口的 ID 先平铺再聚焦；已有浏览窗口和应用文件选择器不作为目标。
Super+Q 与 Alt+Q 通过个人 niri-actions 的 close 动作捕获窗口 ID；Folia 主窗口调用同进程
托盘的隐藏菜单，托盘缺失、菜单不可用或进程不匹配时保留播放器，不退回关闭。
已隐藏时不重复切回显示；其他应用按捕获 ID 原生关闭。两键行为一致，均只对 Folia 主窗口作特殊处理。
两条关闭绑定允许应用抑制，避免在远程接管时误关客户端；Super+Esc 则不可抑制、
不连发，调用外部 `~/.local/libexec/win-shortcuts/control.py toggle`。
此控制层与 `win` 启动器由个人 chezmoi 源独立部署，不属于 Nyxuri 安装清单；
安装前须备好该入口。FreeRDP 的 SDL3 请求会随鼠标／焦点变化重建，原生 Niri
inhibitor toggle 不记忆归属，所以辅助层在客户端进程内保持默认本机、按键切换的模式。
它不替换系统包或启动守护服务；非 FreeRDP 窗口仍调用 Niri 原生动作。
验收除配置校验外，还须在独立 SDL 窗口验证真实内核输入路径的快捷键转发、
反复切换与回焦；旧 FreeRDP 进程必须重新启动才能加载辅助层。
Super+S／A／B／D 分别打开 control-center 的 home／audio／bluetooth／network 页面。
Super+Tab 保留 Star-Ring 入口；在星环中直接输入或按 Tab 进入内置多引擎／AI 搜索，
不添加独立搜索程序或改动上游工具。OCR 菜单键映射截图编辑，OSK 暂为空操作。

`personal/autostart/` 记录个人 XDG 选择。1Password／Clash Verge 仅在公共 autostart
条目缺失时原子补齐；已存在的命令与 Hidden 状态保持用户选择。
ToDesk 是明确的禁用策略：`personal/autostart.py` 在原条目中仅更新 Hidden=true 和
X-GNOME-Autostart-enabled=false；缺失时用禁用模板。此选择对所有桌面生效。
Fcitx5／KDE Connect 使用系统 XDG 条目，CC Switch 不自启动。可选放大镜由 startup.kdl
启动；剪贴板历史使用与 iNiR／ii 相同的 cliphist，生命周期与界面见
[personal-clipboard](personal-clipboard.md)。不启动其他桌面的 shell 或调用它们的 IPC。
四个启用应用单元的 `50-nyxuri-shell.conf` 仅声明 After=nyxuri-shell.service，
让当前 Nyxuri 启动事务中的应用等托盘就绪；没有 Wants/Requires，不会在其他桌面
拉起 Nyxuri。它们同时沿用既有 iNiR 的 compositor ready ExecStartPre。

## 录屏快捷键

`Super+Shift+R` 在个人键位层覆盖上游的配置重载，调用
`noctalia msg plugin noctalia/screen_recorder:service all toggle`。
空闲时开始录制，再按一次停止；按键不连发。录制和待选屏幕的状态由插件处理，
不添加独立脚本、守护进程或第二套进程管理。

需要已安装并启用官方 `noctalia/screen_recorder` 及其依赖；个人部署只添加键位，
不下载安装插件，也不改录制设置。默认 `video_source=portal`，开始时由原生选择器
询问录制目标；目录未自定义时保存到 `~/Videos/Recordings`。快捷键速查归入“录屏”。
需要手动重载 Niri 时仍可用 `niri msg action load-config-file`。

## 全屏截图

`Ctrl+3` 在个人键位层调用 Niri 原生 `screenshot-screen`，直接截取当前聚焦显示器，
复制 PNG 到剪贴板，并按 `screenshot-path` 保存到 `~/Pictures/Screenshots/`。
不打开框选或编辑器，不替换 Ctrl+1、Ctrl+2、Ctrl+Print 或 Mod+Print。
当前会话在最后加载的 `__custom__.kdl` 保留同一绑定，个人源码由安装器复制到
`niri/personal-binds.kdl`，不添加脚本、依赖或后台服务。

`tests/test_personal_screenshots.py` 通过 TempEnv 检查安装输出包含原生全屏绑定；
真实会话另检查按键生成完整屏幕 PNG，以及剪贴板与保存文件一致。

## 原生框选截图与编辑

`Ctrl+2` 调用 `personal/screenshot_edit.py`，部署为 `niri/scripts/screenshot_edit.py`。
由 Niri 内置截图界面框选，优先于 Noctalia／skwd 的独占输入图层：
Ctrl+C 只复制选区，Space 或 Enter 打开 Swappy，Esc 取消。Ctrl+1 仍走 Noctalia。
需要 Niri 的 `ScreenshotCaptured` 事件、Noctalia 和可选编辑器 `swappy`；
个人安装器只部署脚本与键位，不自动安装软件，也不改共享 Swappy 配置。

先订阅当前 Niri 的事件，再请求保存到运行目录中的私有随机路径；
只把该路径的完成事件交给编辑器，忽略其他截图。复制时不另存文件、不打开编辑器、
不收起面板。进入编辑时先保留截图，再收起原有且 ID 未变的 Noctalia 面板及
原本打开的 skwd 选择器，让独立编辑器获得键盘焦点；这不影响截到的面板内容。
等待独占图层退出后，只按本次 Swappy 进程的 PID 聚焦其窗口，不操作其他应用。
临时图片在编辑器退出时清理，不添加常驻服务。

Niri 不发送取消事件；取消后的单次监听最迟三分钟退出，再次截图不用等待它。
同样需在三分钟内确认选区，否则此次 Space／Enter 不再自动打开编辑器。
Swappy 内 Ctrl+C 复制、Ctrl+S 保存、Esc 退出；保存目录与文件名沿用用户自己的配置。
不要使用固定文件名反复覆盖旧图；当前实机采用 `swappy-%Y%m%d-%H%M%S.png`。
首次实机版本保留在 `niri/__custom__/screenshot-edit.py`，现有 Dunder 覆盖不会被安装器改写。

`tests/test_personal_screenshots.py` 用 TempEnv 隔离模拟 compositor／外部工具边界，
检查部署、复制、编辑、取消、不误开其他截图以及临时文件清理。
真实会话另检查两个面板打开时的按键、编辑器焦点、画线及保存结果。

## 截图贴图

`Ctrl+Alt+MouseMiddle` 调用个人 `screenshot_pin.py`，复用 Noctalia 5.4 的区域截图。
本次调用关闭确认、标注、保存和剪贴板输出，只把 PNG 通过 stdin 交给脚本；
不改 Noctalia 全局截图设置或现有截图键。框选后松开左键即贴图，Esc 取消。
Noctalia v5 及 Screen Toolkit v5 均无原生 Pin；后者的迁移说明明确排除了浮动贴图。

`screenshot-pin.qml` 用已安装的 Quickshell 建立 Overlay layer-shell 小窗口，
不保留布局空间、不抢键盘焦点，在当前输出上跨工作区、全屏保持可见。
左键拖动、滚轮缩放、右键关闭；可同时保留多张。位置与大小限制在所属显示器内，
不实现跨显示器拖动或跨登录恢复。关闭时退出该张贴图进程，清理运行目录下
0700 私有目录里的临时 PNG；不上传、不自动落入 Pictures、不覆盖剪贴板。

安装器把两份文件复制到 `niri/scripts/`，并预检 `quickshell`；不构建定制 Noctalia，
不添加常驻服务。当前会话的键位放在最后加载的 `__custom__.kdl`，更新时保留。
`tests/test_personal_screenshot_pin.py` 使用 TempEnv 验证调用参数、PNG 传递、
临时文件生命周期和安装输出；真实输入、渲染、拖动、缩放与关闭另作会话验收。

## 屏幕文字识别

`Super+Shift+X` 调用个人 `screen_ocr.py`，用 slurp 框选屏幕区域，grim 捕获，
Tesseract 以 `chi_sim+eng` 识别中英文，结果作为 UTF-8 纯文字写入 Wayland 剪贴板。
移除相邻汉字间 OCR 插入的空格，保留英文词间空格与原有换行。
按 Esc 取消或识别结果为空时不改剪贴板；失败只显示通用提示，不展示识别内容。
截图与文字在内存中传递，不上传、不另存图片／文字；既有剪贴板历史仍按原策略记录结果。
`Super+Shift+A` 继续打开截图标注，不改变其他截图键位或 Orbit 菜单。

依赖 `slurp`、`grim`、`tesseract`、`wl-clipboard`，以及
`tesseract-data-chi_sim`、`tesseract-data-eng`；通知使用 `libnotify` 的 `notify-send`。
这些是可选 OCR 依赖，不为使用其他桌面功能强制安装；缺少工具时快捷键提示，
语言包缺失或屏幕捕获失败时不覆盖剪贴板。个人安装器将脚本复制到
`niri/scripts/screen_ocr.py`，经现有原子部署和 manifest chmod 规则生效，
不修改上游 `units/`，不添加守护进程。

验证用 `tests/test_personal_screen_ocr.py` 的 TempEnv 隔离测试检查部署、参数、取消、
空结果与失败分支；实际会话还需触发快捷键、框选文字并核对剪贴板。

## Google Lens 截图搜索

`Mod+Shift+S` 在个人层覆盖上游截图动作，调用 `screen_search.py`：slurp 框选，
grim 将选区 PNG 通过内存交给 curl，采用 SekaiPop 的 `files[]` 表单上传
`https://uguu.se/upload`，再由默认浏览器访问 Google Lens 的 `uploadbyurl` 导入图片。
不再使用 curl 直传 Google 后返回的临时搜索会话链接；HTTP 303 不代表图片可在浏览器中搜索。
截图不在本地保存，不改剪贴板；Esc 取消不上传，上传失败或返回非 Uguu HTTPS 图片地址时
提示失败，不打开任意地址。
依赖 `slurp`、`grim`、`curl`、`xdg-open`；可选 `notify-send` 提供失败提示。
用户已接受与 SekaiPop 相同的临时图床边界：选区发送给 Uguu 与 Google，图片可通过
临时链接访问，不适合私密内容；本地不保存图片不等于远端立即删除。
它与本地、不上传的 OCR `Mod+Shift+X` 独立。

## 个人屏幕与显卡

个人部署副本加入 `personal-gpu.kdl`，只 include 登录生成并由 Dunder 规则保留的
`personal-gpu-session__custom__.kdl`。私有 `gpu_session.py` 在 Niri 启动前读取 sysfs：
任一非 eDP/LVDS/DSI 连接器 `connected` 时选 NVIDIA PCI `0000:01:00.0`，
否则选 AMD `0000:06:00.0`；校验 by-path card/render 和 sysfs PCI/vendor，
不硬编码 card 编号，选中设备缺失时拒绝启动。跨 exec 的 POSIX 进程锁阻止第二个实例
改写运行中的 fragment，安装更新也保留该 fragment；不增加热插拔 watcher。

Niri 的最终 argv 保持 `--session --config ~/.config/niri/config.kdl`，以兼容既有
clock controller 的路径授权；主配置和相对 include 保持原样。Shell wrapper
读取同次登录记录，AMD 分支移除 NVIDIA PRIME／GLX／Vulkan 三变量，NVIDIA
分支保留原三变量行为。不改公共默认配置、其它 profile、系统驱动或 clock controller。
只在重新登录时选择；外屏模式接受内屏不可用，插拔后不会切换 GPU。

`personal/monitor.kdl` 是首次部署的个人屏幕默认值：HDMI-A-1 为
2560×1440 @ 143.995 Hz、缩放 1、位置 (-2560, 80)，eDP-2 保持可用。
已有私有 `niri/monitor.kdl` 继续由 manifest 保留，后续安装不强制恢复这套默认值。
持久修改使用 `~/.config/desktop-profiles/nyxuri/niri/monitor.kdl`；Niri Displays 插件
只通过 IPC 临时调整。`nwg-displays` 默认重载公共配置，不能直接用于本隔离会话。

## 个人窗口规则

`personal/window-rules.kdl` 和 `personal/games.kdl` 复制为私有 Niri 的
`personal-window-rules.kdl`／`personal-games.kdl`，在上游 rules、effects、个人覆盖
之后且用户 `__custom__.kdl` 之前加载；不修改公共 Niri 或仓库上游规则。
来源是当前 iNiR 实机的 35-personal-window-rules 与 96-personal-games。
实机已注释掉的全局透明度不迁移，普通窗口透明度沿用 Nyxuri 当前 effects。
个人规则额外按精确 app-id `folia-major` 关闭 Folia 的 background-effect blur，
不修改透明度或全局 blur；该动态属性可随配置热加载生效。

Zotero 的“进度”／“Progress”提示由上游以 `dialog=no` 创建，不能依赖 Niri 的
自动对话框浮动。个人规则按 Zotero app-id 与完整提示标题共同匹配，显式浮动，
空的默认宽高交由应用决定；主库、独立阅读器与笔记不受该规则影响。
依据：[Niri 浮动窗口](https://github.com/niri-wm/niri/blob/main/docs/wiki/Floating-Windows.md)、
[Zotero 进度窗口实现](https://github.com/zotero/zotero/blob/main/chrome/content/zotero/xpcom/progressWindow.js)。
验证：`python3 -m unittest tests/test_personal_window_rules.py`；实机重新触发进度提示，
核对 `niri msg --json windows` 的 `is_floating` 与渲染尺寸。热加载只影响新窗口，
已打开的提示需按窗口 ID 执行 `move-window-to-floating`。

应用规则保留通讯软件、1Password、WPS、scrcpy、音量与代理工具等浮动偏好，
Portal 初始尺寸 960×700、Waydroid 540×960、代理工具 40%×60%，
Firefox Nightly／Brave 与 JetBrains 按原有标题限定；Hermes pet 只匹配独有标题，
关闭其装饰、阴影与模糊，不扩大到主窗口。浮动／尺寸／初始焦点在新窗口创建时应用，
热加载不强制改动已打开窗口，也没有模拟 pin 或全生命周期焦点锁定。

明日方舟以 app-id 和主窗口标题共同匹配，优先 HDMI-A-1，保留不透明、无圆角裁剪
与无装饰；输出不可用时由 Niri 回退。游戏自行控制全屏，不强制 Heroic 或全部 Wine
窗口全屏。窗口规则不覆盖已有上游游戏行为，只覆盖该规则明确声明的属性。
这两个文件由仓库部署更新；实机额外覆盖仍放在最后加载、受保留的 __custom__.kdl。

## 快捷键速查插件

Super+/ 在个人 binds 中覆盖上游 show-hotkey-overlay，打开社区插件
`kenn/keybind-cheatsheet:cheatsheet`。`personal/keybind-cheatsheet.toml` 复制为
私有 Noctalia 的 `zz-personal-cheatsheet.toml`，指定 compositor=niri 及私有
`~/.config/desktop-profiles/nyxuri/niri/config.kdl`，由插件展开 `~` 为当前用户主目录，
避免遗留 `/home/user` 占位符或读取公共 iNiR 快捷键。插件跟随递归 include
解析分拆配置；缓存刷新命令为 `noctalia msg plugin kenn/keybind-cheatsheet:data all refresh`。

插件源码由 Noctalia 自己的 community 源下载管理，不在仓库内复制第三方代码。
当前实例已通过 `noctalia msg plugins enable kenn/keybind-cheatsheet` 安装启用，
启用状态由私有 GUI 状态保存。首次新安装需同样启用一次；个人安装只部署键位和
插件设置，不在部署循环里下载插件。Ctrl+Super+/ 编辑配置的键位不变。
个人设置使用插件原生 `modifier_labels = { SUPER = "Mod", MOD = "Mod" }`，
统一 Niri 及输入法快捷键里的修饰键显示；不修改插件源码或实际键位含义。

部署时 `personal/cheatsheet_categories.py` 只为私有副本的 config、binds 和两份
个人 binds 添加插件支持的 `// #"分类"` 注释，不改快捷键动作或第三方插件源码。
按动作区分窗口焦点、显示器／工作区、移动、尺寸、布局、浮动、全屏、音量、媒体、
截图、壁纸、电源、终端及设置等用途。插件未知动作才落入“其他”；用户自定义文件
仍原样保留，可用同样注释指定分类。

GTK3／GTK4 的动态模板在个人配置中显式启用，读取私有 Noctalia 素材；
命名 GTK3 主题、GTK4 共享 CSS 及首次迁移的重开要求见[个人配色](personal-appearance.md#gtk3-命名主题与热重载)。
