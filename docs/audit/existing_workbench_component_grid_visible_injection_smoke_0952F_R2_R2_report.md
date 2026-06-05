# 0952F_R2_R2 Existing Workbench Component Grid Visible Injection Smoke

## 前序状态

0952F_R2_R1 已通过，右侧 `componentGrid` 可见层注入修复完成。本轮只做独立浏览器 smoke，验证修复后的现有工作台在真实页面环境中稳定可见、可点击、可记录动作事件。

## 本轮定位

本轮是 `browser_smoke_only`。没有修改 adapter、fixture、`index.html` 或 backend；没有执行 runner；没有调用 provider；没有创建 endpoint；没有接 memory / Feishu / scoring / export / deploy；没有 seal。

## 浏览器打开

目标入口：

`frontend/workbench/index.html`

打开方式：

`http://127.0.0.1:8082/frontend/workbench/index.html`

## Smoke 结果

- `browser_opened=true`
- `prototype_loader_present=true`
- `fixture_loaded=true`
- `adapter_loaded=true`
- `existing_runtime_client_detected=true`
- `existing_dynamic_cards_detected=true`
- `existing_message_renderer_detected=true`
- `standalone_page_used=false`
- `component_grid_updated=true`
- `component_grid_visible_0952f_card_count=12`
- `component_grid_0952f_card_count=12`
- `runtime_state_0952f_card_count=12`
- `dom_0952f_action_card_count=12`
- `missing_visible_titles=[]`
- `chat_stream_updated=true`
- `chat_stream_followup_visible=true`
- `action_event_log_updated=true`
- `teacher_action_smoke_passed=true`
- `regenerate_blocked_prototype_visible=true`

12 张标题均在右侧现有工作区可见：

`课题理解`、`教学目标`、`重难点`、`青绿设色规律`、`课堂流程`、`教师关键提问`、`学生活动`、`板书 / 大屏设计`、`评价方式`、`风险与调整`、`小备自查`、`下一步精修建议`。

## 教师动作证据

本轮点击了第一张卡的：

- `采纳`
- `追问`
- `重生成`

runtime action event 中出现 `teacher_card_action`，且 `重生成` 被记录为 `regenerate_blocked_prototype`，detail 为 `provider_call_blocked`，`provider_called=false`。

## Console / Network Caveat

浏览器证据中仍有既有工作台的 API/CORS/404/501 噪声，包括 `/api/workbench/ai/status` 与 `/api/workbench/candidate/accept-dry-run`。这些请求来自现有 workbench 脚本，不是本轮 0952F_R1 adapter 新增 provider 行为，也没有产生 provider 调用、backend 修改、endpoint 创建或正式生成。

## 边界结果

- `provider_called=false`
- `new_generation_performed=false`
- `runner_executed=false`
- `endpoint_created=false`
- `production_endpoint_created=false`
- `backend_modified=false`
- `memory_read=false`
- `memory_write=false`
- `feishu_writeback=false`
- `formal_scoring=false`
- `formal_export=false`
- `database_write=false`
- `server_deploy=false`
- `seal_performed=false`
- `seal_allowed=false`
- `frontend_source_modified_in_0952F_R2_R2=false`
- `adapter_modified_in_0952F_R2_R2=false`
- `index_html_modified_in_0952F_R2_R2=false`
- `fixture_modified_in_0952F_R2_R2=false`

## Validator

`ALL_0952F_R2_R2_EXISTING_WORKBENCH_COMPONENT_GRID_VISIBLE_INJECTION_SMOKE_CHECKS_OK`

## Final Status

`EXISTING_WORKBENCH_COMPONENT_GRID_VISIBLE_INJECTION_SMOKE_PASS`

## Recommended Next Stage

`0952F_R3_EXISTING_WORKBENCH_TEACHER_EXPERIENCE_REVIEW`
