# Changelog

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