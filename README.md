# netdash for Home Assistant

把自建网关面板 **netdash** 的实时指标接入 Home Assistant。
`local_polling` 集成：HA 直接拉取 netdash 的 `/api/ha` 接口，不经过云端、不需要 MQTT broker。

> ⚠️ 本集成对应的是 **netdash 网关面板**（自建项目，非官方）。netdash 需要能从 HA 所在网络访问。

## 功能

- 一个设备（`netdash`）+ 自动创建的传感器，覆盖：
  - **速率/流量**：实时上下行（Mbps）、今日/累计流量、包速率、今日峰值
  - **链路质量**：网关/阿里 DNS/IPv6 延迟、抖动、丢包、国内外 DNS 解析耗时
  - **系统**：CPU、内存、磁盘、conntrack 使用率、TCP 状态、连接数
  - **DHCP**：租约数、固定绑定、地址池使用率、服务状态
  - **健康状态**：PPPoE / honk / MSS / NTP / IPv6 / DHCP（binary_sensor）
  - **分流**：代理/直连连接数、honk 节点数、国内外出口 IP
  - **运维**：定时任务失败数、全局状态（ok / warn / bad）

## 安装（HACS）

1. HACS → **集成** → 右上角 ⋮ → **自定义仓库**
   - 仓库地址：`https://github.com/oupengopu/netdash-ha`
   - 类别：**Integration**
2. 搜索 `netdash` → **下载** → 重启 Home Assistant
3. **设置 → 设备与服务 → 添加集成 → netdash**
   - `netdash URL`：例如 `http://192.168.1.10:8888`（填你自己的 netdash 面板地址）
   - `API Token`：netdash 面板「API Token」卡片 → 生成 / 轮换，复制 40 位 token

## 手动安装

把 `custom_components/netdash/` 复制到 HA 的 `/config/custom_components/netdash/`，重启 HA，
然后按上面第 3 步添加集成。

## 配置

| 字段 | 说明 |
| --- | --- |
| netdash URL | `http://<netdash-ip>:8888`，末尾不要带 `/api` |
| API Token | netdash 面板生成，存在 `/etc/netdash/apitoken.json` |
| 轮询间隔 | 集成 → 配置 → 选项，默认 30 秒（10~600） |

> Token 轮换后：集成会报 `invalid_auth`，在「设备与服务 → netdash → 重新配置」里换成新 token 即可。

## 实体

`sensor.netdash_*` 共 40+ 个，按 `name` 自动生成；常用：

```
sensor.netdash_rx_mbps         实时下载 (Mbps)
sensor.netdash_tx_mbps         实时上传 (Mbps)
sensor.netdash_today_rx_gb     今日下行 (GB)
sensor.netdash_lat_gw_ms       网关延迟 (ms)
sensor.netdash_lat_dns_ms      阿里 DNS 延迟 (ms)
sensor.netdash_dhcp_pct        DHCP 地址池使用率 (%)
sensor.netdash_lat_v6_ms       IPv6 延迟 (ms)
sensor.netdash_cron_failed     定时任务失败数
sensor.netdash                 全局状态：ok / warn / bad

binary_sensor.netdash_pppoe    PPPoE 在线
binary_sensor.netdash_dhcp     DHCP 服务
binary_sensor.netdash_honk     honk 代理
binary_sensor.netdash_mss      MSS 钳位
binary_sensor.netdash_ntp      NTP 同步
binary_sensor.netdash_ipv6     IPv6 可用

sensor.netdash_devices          设备列表（含在线/离线状态，属性 devices）
```

## 自动化示例

```yaml
automation:
  - alias: "PPPoE 掉线通知"
    trigger:
      - platform: state
        entity_id: binary_sensor.netdash_pppoe
        from: "on"
        to: "off"
        for: "00:02:00"
    action:
      - service: persistent_notification.create
        data:
          title: "PPPoE 掉线"
          message: "netdash 报告 ppp0 无 IPv4"

  - alias: "DHCP 地址池告警"
    trigger:
      - platform: numeric_state
        entity_id: sensor.netdash_dhcp_pct
        above: 90
        for: "00:10:00"
    action:
      - service: persistent_notification.create
        data:
          title: "DHCP 地址池 >90%"
          message: "当前 {{ states('sensor.netdash_dhcp_pct') }}%"
```

## 数据来源

netdash 提供扁平接口（专为 HA 优化，单位统一）：

```
GET http://<netdash-ip>:8888/api/ha?token=<API_TOKEN>
```

无 token 返回 401。字段示例：

```json
{
  "status": "ok", "warn_count": 0,
  "pppoe_ip": "10.0.0.2", "pppoe_up": 1,
  "rx_mbps": 0.46, "tx_mbps": 0.29,
  "lat_gw_ms": 0.9, "lat_dns_ms": 21.4,
  "dhcp_leases": 4, "dhcp_pct": 13.6,
  "online_devices": 53, "total_devices": 60,
  "mss_ok": 1, "ntp_ok": 1, "ipv6_ok": 1,
  "cron_total": 5, "cron_failed": 0
}
```

## 故障排查

| 现象 | 处理 |
| --- | --- |
| `cannot_connect` | 检查 URL、HA 是否能访问 `http://<netdash-ip>:8888/api/ha`，确认没有防火墙拦截 |
| `invalid_auth` | token 错误或已轮换，重新生成并更新集成 |
| 实体不可用 | 看 `设置 → 设备与服务 → netdash → 重新加载`；HA 日志过滤 `netdash` |
| 数据不更新 | 检查 netdash 侧 `systemctl status netdash`，以及 `/api/ha` 返回是否变化 |

## 实时 DHCP 租约事件（v0.4.0）

集成启动后会向 netdash 建立一条**长轮询**连接，Kea 租约事件一发生就立即在
Home Assistant 事件总线触发：

```
事件类型：netdash_lease_event
```

常见字段：

```json
{
  "event": "lease4_renew",
  "ip": "192.168.31.100",
  "mac": "aa:bb:cc:dd:ee:ff",
  "hostname": "device-name",
  "client_id": "...",
  "subnet_id": "1",
  "state": "0",
  "valid_lifetime": "21600",
  "cltt": "...",
  "source": "kea",
  "ts": 1797139000,
  "seq": 1
}
```

`event` 可能是：

- `lease4_renew`
- `leases4_committed`
- `lease4_release`
- `lease4_expire`
- `lease4_recover`
- `lease4_decline`

HA 自动化：

```yaml
automation:
  - alias: "DHCP 新租约通知"
    trigger:
      - platform: event
        event_type: netdash_lease_event
        event_data:
          event: leases4_committed
    action:
      - service: persistent_notification.create
        data:
          title: "DHCP 租约事件"
          message: "{{ trigger.event.data.ip }} → {{ trigger.event.data.hostname }}"
```

Node-RED 用 **Events: all** 节点：

```
Event Type: netdash_lease_event
```

不需要再轮询 `sensor.netdash_devices`。

## 隐私

- 本集成**只在自己内网**访问你填写的 netdash 地址，不上传任何数据
- 仓库不含任何真实 IP、token、设备名、主机名（示例一律用占位符）

## 许可

MIT
## 设备列表（单个传感器）

不按设备建实体，只用 **一个** 传感器 `sensor.netdash_devices`：

- `state` = 在线设备数
- `attributes.devices` = **全部设备列表**（在线 + 离线都会列出）
  每项含：`name` / `ip` / `mac` / `vendor` / `link`（有线/2.4G/5G）/ `type` /
  `online`（true/false）/ `status`（在线/离线）/ `online_src` / `last_offline`
- `attributes.online_count` = 在线数量
- `attributes.offline_count` = 离线数量
- `attributes.total_count` = 设备总数

### 自动化示例

某设备离线时触发（以 `客厅电视` 为例，按 `online` 字段判断）：

```yaml
automation:
  - alias: "客厅电视离线 5 分钟"
    trigger:
      - platform: template
        value_template: >
          {{ state_attr('sensor.netdash_devices','devices')
             | selectattr('name','eq','客厅电视')
             | selectattr('online','eq',false) | list | count > 0 }}
        for: "00:05:00"
    action:
      - service: persistent_notification.create
        data:
          title: "客厅电视离线"
          message: "已离线 5 分钟"
```

某设备上线时触发：

```yaml
automation:
  - alias: "客厅电视上线"
    trigger:
      - platform: template
        value_template: >
          {{ state_attr('sensor.netdash_devices','devices')
             | selectattr('name','eq','客厅电视')
             | selectattr('online','eq',true) | list | count > 0 }}
    action:
      - service: persistent_notification.create
        data:
          title: "客厅电视上线"
```

在模板里查任意设备：

```jinja
{{ state_attr('sensor.netdash_devices','devices') | map(attribute='name') | list }}
{{ state_attr('sensor.netdash_devices','devices')
   | selectattr('name','eq','客厅电视') | map(attribute='status') | list }}
{{ state_attr('sensor.netdash_devices','online_count') }}
{{ state_attr('sensor.netdash_devices','offline_count') }}
```

> 设备名/在线判定来自 netdash（ping + iKuai + ARP 综合），`online_src` 告诉你判定来源（`ping` / `ikuai` / `arp` / `offline`）。