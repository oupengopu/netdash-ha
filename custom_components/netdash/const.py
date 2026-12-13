"""Constants for the netdash integration."""

from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntityDescription,
)
from homeassistant.components.sensor import (
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    UnitOfDataRate,
    UnitOfInformation,
    UnitOfTime,
)

DOMAIN = "netdash"

CONF_HOST = "host"
CONF_TOKEN = "token"

DEFAULT_SCAN_INTERVAL = 30
MIN_SCAN_INTERVAL = 10
MAX_SCAN_INTERVAL = 600

API_PATH = "/api/ha"
LEASE_EVENTS_PATH = "/api/lease_events"
LEASE_EVENT_TYPE = "netdash_lease_event"

MANUFACTURER = "netdash"
MODEL = "Gateway Dashboard"


def _sensor(
    key: str,
    name: str,
    *,
    icon: str | None = None,
    unit: str | None = None,
    state_class: SensorStateClass | None = None,
    device_class: str | None = None,
) -> SensorEntityDescription:
    return SensorEntityDescription(
        key=key,
        name=name,
        icon=icon,
        native_unit_of_measurement=unit,
        state_class=state_class,
        device_class=device_class,
        # 数据来自本地网关，值变化频繁；不设 entity_registry_enabled_default=False
    )


# 传感器定义：key 与 netdash /api/ha 返回的字段一一对应
SENSORS: tuple[SensorEntityDescription, ...] = (
    _sensor("rx_mbps", "RX", icon="mdi:download-network",
            unit=UnitOfDataRate.MEGABITS_PER_SECOND, state_class=SensorStateClass.MEASUREMENT),
    _sensor("tx_mbps", "TX", icon="mdi:upload-network",
            unit=UnitOfDataRate.MEGABITS_PER_SECOND, state_class=SensorStateClass.MEASUREMENT),
    _sensor("peak_rx_mbps", "Peak RX", icon="mdi:chart-timeline-variant",
            unit=UnitOfDataRate.MEGABITS_PER_SECOND, state_class=SensorStateClass.MEASUREMENT),
    _sensor("peak_tx_mbps", "Peak TX", icon="mdi:chart-timeline-variant",
            unit=UnitOfDataRate.MEGABITS_PER_SECOND, state_class=SensorStateClass.MEASUREMENT),
    _sensor("today_rx_gb", "Today RX", icon="mdi:calendar-arrow-down",
            unit=UnitOfInformation.GIGABYTES, state_class=SensorStateClass.TOTAL),
    _sensor("today_tx_gb", "Today TX", icon="mdi:calendar-arrow-up",
            unit=UnitOfInformation.GIGABYTES, state_class=SensorStateClass.TOTAL),
    _sensor("rx_total_gb", "Total RX", icon="mdi:counter",
            unit=UnitOfInformation.GIGABYTES, state_class=SensorStateClass.TOTAL_INCREASING),
    _sensor("tx_total_gb", "Total TX", icon="mdi:counter",
            unit=UnitOfInformation.GIGABYTES, state_class=SensorStateClass.TOTAL_INCREASING),
    _sensor("rx_pps", "RX Packets",
            unit="pps", state_class=SensorStateClass.MEASUREMENT),
    _sensor("tx_pps", "TX Packets",
            unit="pps", state_class=SensorStateClass.MEASUREMENT),
    _sensor("cpu_pct", "CPU", icon="mdi:cpu-64-bit",
            unit=PERCENTAGE, state_class=SensorStateClass.MEASUREMENT),
    _sensor("mem_pct", "Memory", icon="mdi:memory",
            unit=PERCENTAGE, state_class=SensorStateClass.MEASUREMENT),
    _sensor("disk_pct", "Disk", icon="mdi:harddisk",
            unit=PERCENTAGE, state_class=SensorStateClass.MEASUREMENT),
    _sensor("lat_gw_ms", "Lat GW ms", icon="mdi:lan-connect",
            unit=UnitOfTime.MILLISECONDS, state_class=SensorStateClass.MEASUREMENT),
    _sensor("lat_dns_ms", "Lat DNS ms", icon="mdi:dns",
            unit=UnitOfTime.MILLISECONDS, state_class=SensorStateClass.MEASUREMENT),
    _sensor("lat_v6_ms", "Lat V6 ms", icon="mdi:ipv6",
            unit=UnitOfTime.MILLISECONDS, state_class=SensorStateClass.MEASUREMENT),
    _sensor("jitter_ms", "Jitter", icon="mdi:pulse",
            unit=UnitOfTime.MILLISECONDS, state_class=SensorStateClass.MEASUREMENT),
    _sensor("loss_pct", "Packet Loss", icon="mdi:signal-off",
            unit=PERCENTAGE, state_class=SensorStateClass.MEASUREMENT),
    _sensor("dns_cn_ms", "DNS CN", icon="mdi:dns",
            unit=UnitOfTime.MILLISECONDS, state_class=SensorStateClass.MEASUREMENT),
    _sensor("dns_foreign_ms", "DNS Foreign", icon="mdi:dns",
            unit=UnitOfTime.MILLISECONDS, state_class=SensorStateClass.MEASUREMENT),
    _sensor("dns_cn_fail", "DNS CN Failures", icon="mdi:alert-circle-outline",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("dns_foreign_fail", "DNS Foreign Failures", icon="mdi:alert-circle-outline",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("tcp_estab", "TCP Established", icon="mdi:lan",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("tcp_tw", "TCP TIME_WAIT", icon="mdi:lan-pending",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("tcp_orphan", "TCP Orphaned", icon="mdi:lan-disconnect",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("conntrack", "Conntrack", icon="mdi:table-network",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("conntrack_pct", "Conntrack Usage", icon="mdi:table-network",
            unit=PERCENTAGE, state_class=SensorStateClass.MEASUREMENT),
    _sensor("conn_proxy", "Proxied Connections", icon="mdi:shield-lock",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("conn_direct", "Direct Connections", icon="mdi:shield-off",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("honk_conns", "honk Connections", icon="mdi:connection",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("honk_nodes", "honk Nodes", icon="mdi:server-network",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("dhcp_leases", "DHCP Leases", icon="mdi:ip-network",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("dhcp_static", "DHCP Reservations", icon="mdi:ip-network-outline",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("dhcp_used", "DHCP Used", icon="mdi:ip-network",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("dhcp_pool", "DHCP Pool", icon="mdi:ip-network",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("dhcp_pct", "DHCP Pool Usage", icon="mdi:ip-network",
            unit=PERCENTAGE, state_class=SensorStateClass.MEASUREMENT),
    _sensor("online_devices", "Online Devices", icon="mdi:devices",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("total_devices", "Total Devices", icon="mdi:devices",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("mss_miss", "MSS Misses", icon="mdi:call-split",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("mss_hits", "MSS Clamped", icon="mdi:call-split",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("mss_syn", "MSS SYNs", icon="mdi:call-split",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("mss_mtu", "MSS MTU", icon="mdi:call-split",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("cron_failed", "Cron Failures", icon="mdi:calendar-alert",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("warn_count", "Warning Count", icon="mdi:alert",
            state_class=SensorStateClass.MEASUREMENT),
    _sensor("pppoe_ip", "PPPoE IP", icon="mdi:wan"),
    _sensor("exit_cn", "Exit IP (CN)", icon="mdi:map-marker"),
    _sensor("exit_foreign", "Exit IP (Foreign)", icon="mdi:map-marker-path"),
)

BINARY_SENSORS: tuple[BinarySensorEntityDescription, ...] = (
    BinarySensorEntityDescription(
        key="pppoe_up", name="PPPoE", icon="mdi:wan",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
    ),
    BinarySensorEntityDescription(
        key="dhcp_active", name="DHCP Service", icon="mdi:ip-network",
        device_class=BinarySensorDeviceClass.RUNNING,
    ),
    BinarySensorEntityDescription(
        key="honk_active", name="honk Proxy", icon="mdi:shield-check",
        device_class=BinarySensorDeviceClass.RUNNING,
    ),
    BinarySensorEntityDescription(
        key="mss_ok", name="MSS Clamp", icon="mdi:call-split",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
    ),
    BinarySensorEntityDescription(
        key="ntp_ok", name="NTP Sync", icon="mdi:clock-check",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
    ),
    BinarySensorEntityDescription(
        key="ipv6_ok", name="IPv6", icon="mdi:ipv6",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
    ),
)