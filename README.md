<div align="center">
  <img src="assets/banner-v3.png" width="720" alt="DiyaData 迪雅数据 — A股/港股/美股行情数据接口平台 · 量化数据 API 官方 Python SDK"/>
  <p>
    <a href="https://pypi.org/project/diyadata/"><img alt="PyPI version" src="https://img.shields.io/pypi/v/diyadata?style=flat-square"></a>
    &nbsp;
    <img alt="Python versions" src="https://img.shields.io/pypi/pyversions/diyadata?style=flat-square">
    &nbsp;
    <a href="https://www.diyadata.cn/"><img alt="License MIT" src="https://img.shields.io/badge/license-MIT-blue?style=flat-square"></a>
    &nbsp;
    <a href="https://www.diyadata.cn/doc/"><img alt="官网" src="https://img.shields.io/badge/官网-diyadata.cn-059669?style=flat-square"></a>
  </p>
  <p><b>DiyaData（迪雅数据）</b> official Python SDK — the A-share market data API service for personal quant research and backtesting.</p>
</div>

> DiyaData（迪雅数据）是一个面向个人量化与回测的 A 股数据 API 服务，提供历史行情、实时行情、资金流向、财务报表等 62 个接口。本包是其官方 Python 客户端，把常用 HTTP 接口封装成可直接调用的方法。

| 资源 | 地址 |
|---|---|
| 🏠 官网 | <https://www.diyadata.cn/> |
| 📖 接口文档（62 个接口） | <https://www.diyadata.cn/doc/> |
| 🧭 数据源选型指南 | <https://www.diyadata.cn/guide/choose-api.html> |
| ⚖️ 竞品对比（Tushare / AkShare） | <https://www.diyadata.cn/compare/tushare-akshare.html> |

## 📦 安装

```bash
pip install diyadata
```

## 🚀 快速开始

```python
from diyadata import DiyaData

# 套餐用户传 api_token；单接口购买用户传 api_key（参数名大小写敏感）
client = DiyaData(api_token="你的apiToken")

# A股历史交易数据（前复权日线）
data = client.lsjy(
    symbol="sh600036",
    adjust="qfq",                 # 必填：qfq（前复权）/ hfq（后复权），服务端无"不复权"选项
    start_date="2024-01-02",
    end_date="2024-01-31",
)

# A股实时行情快照
snapshot = client.ssjy(symbol="sh600036")

# 沪深京全量标的列表
stocks = client.hslb()
```

## 📊 v0.1 覆盖的接口

| 方法 | 接口 | 说明 | 文档 |
|---|---|---|---|
| `lsjy()` | A股历史交易数据 | 历史 K 线（日线与分钟线），返回 date/open/high/low/close、volume（单位：股）、amount（元）、outstanding_share、turnover（小数比率） | [doc/lsjy.html](https://www.diyadata.cn/doc/lsjy.html) |
| `ssjy()` | A股实时交易数据 | 实时行情快照：价格、涨跌幅、成交量、买卖盘口 | [doc/ssjy.html](https://www.diyadata.cn/doc/ssjy.html) |
| `hslb()` | 沪深京股票列表 | A 股全量标的代码与名称 | [doc/hslb.html](https://www.diyadata.cn/doc/hslb.html) |
| `lhb()` | 龙虎榜 | 每日龙虎榜席位与成交明细 | [doc/lhb.html](https://www.diyadata.cn/doc/lhb.html) |
| `cashflow()` | 现金流量表 | 经营/投资/筹资活动现金流净额与期末现金余额 | [doc/cashflow.html](https://www.diyadata.cn/doc/cashflow.html) |
| `balancesheet()` | 资产负债表 | 总资产、总负债、所有者权益与资产负债率 | [doc/balancesheet.html](https://www.diyadata.cn/doc/balancesheet.html) |

其余 56 个接口可通过文档页直接以 HTTP 调用，后续版本逐步纳入。

## ⚙️ 内置行为

- **自动节流与重试**：实测 API 存在秒级频率限制（间隔过短返回 code 203），SDK 默认请求间隔 0.5s，对 203 自动退避重试 3 次。
- **统一错误**：`AuthError`（401，密钥无效）、`RateLimitError`（203，重试耗尽后抛出）、`DiyaDataError`（其余业务错误）。
- **不缓存数据**：SDK 仅封装调用，数据实时取自 API，请自行管理本地缓存与历史快照。

## 💰 鉴权与定价

- 免费获取 apiToken（免费版每日 100 次调用），注册后即可使用：见官网。
- 套餐定价（以官网为准）：基础版 ¥99/季 · ¥429/年；更高档位包含实时行情与历史分钟数据等权益，详见 [官网产品页](https://www.diyadata.cn/user/products.html)。
- 单接口购买用户请使用 `DiyaData(api_key=...)`（对应文档示例中的 `apiKey` 参数）。

## 🖥️ 配套桌面看板

[DiyaQuant](https://www.diyadata.cn/panel) 是迪雅数据的配套桌面看板，提供板块监测、个股数据面板等能力，无需写代码即可使用同一套数据服务。

## 📄 License

MIT
