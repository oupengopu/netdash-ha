# Changelog

## 0.4.0 (2026-12-13)

- **Kea 租约事件实时推送**（不再等轮询）
  - 集成通过 netdash `/api/lease_events` 长轮询，收到事件立刻在 HA 事件总线触发
  - 事件类型：`netdash_lease_event`
  - 字段：`event` / `ip` / `mac` / `hostname` / `client_id` / `subnet_id` / `state` / `valid_lifetime` / `cltt` / `source` / `ts` / `seq`
  - 支持 Kea hook：`lease4_renew`、`leases4_committed`、`lease4_release`、`lease4_expire`、`lease4_recover`、`lease4_decline`
- Node-RED 用 **Events: all** 监听 `netdash_lease_event` 即可，不需要轮询 `sensor.netdash_devices`

## 0.3.1 (2026-12-13)

- **设备列表包含离线条目**：`sensor.netdash_devices` 的 `attributes.devices` 现在包含全部设备
  - 每项新增 `online`（true/false）、`status`（在线/离线）、`last_offline`
  - 新增 `online_count`，保留 `offline_count` / `total_count`
  - `state` 仍为在线设备数，不破坏已有自动化
- 自动化示例改为按 `online` / `status` 过滤

## 0.3.0 (2026-12-11)

- **重做设备在线状态**：不再为每台设备建实体，改为单个 sensor.netdash_devices`n  - state = 在线设备数
  - attributes.devices = 在线设备列表（name/ip/mac/vendor/link/type/online_src）
  - attributes.offline_count / total_count
- 移除 device_tracker 平台

## 0.2.0 (2026-12-11)

- 新增 **device_tracker**：每个局域网设备一个实体（home=在线 / not_home=离线）
  - 动态跟随 netdash 设备列表（新设备自动出现，消失的设备变为不可用）
  - 属性：ip / mac / vendor / link / type / online_src / last_offline
- 对应 netdash /api/ha 新增 devices 列表

## 0.1.3 (2026-12-10)

- 修复 hassfest：manifest 键按字母序排列
- 增加 brand/icon.png、logo.png（HACS brands 校验）

## 0.1.2 (2026-12-10)

- 修复 manifest.json（integration_type: hub、version 0.1.2）

## 0.1.1 (2026-12-10)

- 修正模板实体命名（sensor.netdash_lat_v6_ms 等与文档一致）
- hacs.json 最低 HA 版本 2024.11.0
- manifest 增加 integration_type: hub`n
## 0.1.0 (2026-12-10)

- 首个版本
- `local_polling` 集成：从 netdash `/api/ha` 拉取指标
- 40+ 传感器 + 6 个 binary_sensor（PPPoE / DHCP / honk / MSS / NTP / IPv6）
- 配置流（URL + API Token）、选项流（轮询间隔 10~600 秒）
- 支持中文/英文本地化