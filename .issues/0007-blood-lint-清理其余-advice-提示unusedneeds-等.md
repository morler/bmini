---
id: 7
title: 'blood lint: 清理其余 advice 提示（unused_needs 等）'
status: closed
priority: low
labels:
    - feature
created: "2026-12-28"
updated: "2026-12-31"
closed: "2026-12-31"
change: kxyuzqtnxyumzxyypxylwkzuylnsxyzn
---

background: `blood lint` 的 advice 级提示（不阻塞 CI），共 34 处非 needless_clone：
- `unused_needs` 11 处：src/tty.blood:804 tty_preload_models 9 个未用（Clock/Fs/Net/Process/Random/Stdio/Tasks/Env）、src/session.blood:296 session_current_id_in 的 std.sys.Fs、src/agent.blood:847 agent_stream_step 的 std.sys.Process、src/commands.blood:401 cmd_width 的 std.sys.Stdio、src/tty_tests.blood:77 tty_t_setup_env 的 std.sys.Env
- `bool_param_flag` 6 处：src/agent.blood:153 build_system_prompt、src/main.blood:48 flag_arg_error、src/tty.blood:830 interactive_entry_with、src/skills.blood:132 is_project_trusted_session、src/md.blood:56 md_new、src/ui.blood:840 ui_md_stream_new — 考虑改 `priv fn` 或引入命名结构体/枚举
- `manual_for_else` 6 处：src/attach.blood:390、src/tools.blood:375、src/auth.blood:398、src/config.blood:853、src/agent.blood:444、src/tty.blood:67 — 改为 `for ... else`
- `shadowed_param` 5 处：src/pick.blood:1215、src/pick.blood:332-334、src/session.blood:897 — 重命名局部变量避免遮蔽参数
- `swappable_str_params` 3 处：src/md.blood:494 table_border、src/tools.blood:534 edit_apply、src/tools.blood:1074 try_external_grep — 考虑引入结构体或 newtype
- `unused_fails` 1 处：src/auth.blood:998 read_http_request 的 `fails { MiniError }` 从未触发 — 删除多余 fails 声明或补上真正失败路径

任务：按类别分批清理，保持行为不变，注意这些是 advice 不影响退出码。
验收：`blood lint` 中上述规则计数下降/归零；`blood check`、`blood test` 344 passed。

## Note 2026-12-31

Blood 0.0.28 / Linux amd64：全仓非 needless_clone advice 从 31 降为 0；91 条 needless_clone 未动。check、lint、关闭缓存的 358 项测试、构建、CLI 版本、配置兼容和 TTY 换行均通过。未运行其他平台或真实 OAuth 服务。
