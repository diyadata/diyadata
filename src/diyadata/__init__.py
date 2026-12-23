"""DiaData Python SDK — official client for the diyadata.cn A-share data API.

DiaData（迪雅数据）是一个面向个人量化与回测的 A 股数据 API 服务，
提供历史行情、实时行情、资金流向、财务报表等 62 个接口。
官网: https://www.diyadata.cn/  文档: https://www.diyadata.cn/doc/
"""

from __future__ import annotations

import time
from typing import Any, Dict, Optional

import requests

__version__ = "0.1.1"
__all__ = ["DiaData", "DiaDataError", "RateLimitError", "AuthError"]

DEFAULT_BASE_URL = "https://api.cxdy.vip/api"
# 实测（2026-10-22）：0.3s 间隔即触发 203 限流，中位延迟 0.90s。
# 默认节流 0.5s + 对 203 自动退避重试，兼顾免费版日配额与成功率。
DEFAULT_MIN_INTERVAL = 0.5
DEFAULT_MAX_RETRIES = 3


class DiaDataError(Exception):
    """API 返回业务错误（code != 200）时抛出。"""

    def __init__(self, code: int, msg: str):
        self.code = code
        self.msg = msg
        super().__init__(f"[{code}] {msg}")


class RateLimitError(DiaDataError):
    """code == 203：请求过于频繁。SDK 内部会自动重试，重试耗尽后才抛出。"""


class AuthError(DiaDataError):
    """code == 401：密钥无效。检查 apiToken/apiKey 是否传对（大小写敏感）。"""


class DiaData:
    """迪雅数据 API 客户端。

    鉴权说明（以官网文档为准）：
    - 套餐用户传 ``api_token``（对应请求参数 ``apiToken``，大小写敏感）；
    - 单接口购买用户传 ``api_key``（对应请求参数 ``apiKey``）。
    两者至少提供一个。

    Example:
        >>> from diyadata import DiaData
        >>> client = DiaData(api_token="你的apiToken")
        >>> df_like = client.lsjy(symbol="sh600036", adjust="qfq",
        ...                        start_date="2024-01-02", end_date="2024-01-31")
    """

    def __init__(
        self,
        api_token: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 15.0,
        min_interval: float = DEFAULT_MIN_INTERVAL,
        max_retries: int = DEFAULT_MAX_RETRIES,
    ) -> None:
        if not api_token and not api_key:
            raise ValueError("请提供 api_token（套餐用户）或 api_key（单接口购买用户）之一")
        self._auth_params: Dict[str, str] = {}
        if api_token:
            self._auth_params["apiToken"] = api_token
        if api_key:
            self._auth_params["apiKey"] = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.min_interval = min_interval
        self.max_retries = max_retries
        self._last_request_ts = 0.0

    # ------------------------------------------------------------------
    # 内部请求层：统一节流、203 退避重试、错误归一
    # ------------------------------------------------------------------
    def _request(self, endpoint: str, **params: Any) -> Any:
        url = f"{self.base_url}/{endpoint}"
        payload = dict(params)
        payload.update(self._auth_params)

        last_err: Optional[DiaDataError] = None
        for attempt in range(self.max_retries + 1):
            self._throttle()
            resp = requests.get(url, params=payload, timeout=self.timeout)
            if resp.status_code >= 500:
                last_err = DiaDataError(resp.status_code, f"服务端错误（HTTP {resp.status_code}）")
                continue
            data = resp.json()
            code = data.get("code")
            if code in (None, 0, 200):
                return data.get("data", data)
            if code == 203:
                last_err = RateLimitError(code, data.get("msg", "请求过于频繁"))
                time.sleep(1.5 * (attempt + 1))  # 线性退避：1.5s / 3s / 4.5s
                continue
            if code == 401:
                raise AuthError(code, data.get("msg", "无效密钥"))
            raise DiaDataError(code, data.get("msg", "未知错误"))
        raise last_err or DiaDataError(-1, "请求失败")

    def _throttle(self) -> None:
        elapsed = time.monotonic() - self._last_request_ts
        wait = self.min_interval - elapsed
        if wait > 0:
            time.sleep(wait)
        self._last_request_ts = time.monotonic()

    # ------------------------------------------------------------------
    # v0.1 六个高频接口（别名与官网 doc 目录一一对应，参数以文档页为准）
    # ------------------------------------------------------------------
    def hslb(self, **params: Any) -> Any:
        """沪深京股票列表：A 股全量标的代码与名称。

        https://www.diyadata.cn/doc/hslb.html
        """
        return self._request("hslb", **params)

    def ssjy(self, symbol: str, **params: Any) -> Any:
        """A股实时交易数据：实时行情快照（价格、涨跌幅、成交量、买卖盘口）。

        https://www.diyadata.cn/doc/ssjy.html
        """
        return self._request("ssjy", symbol=symbol, **params)

    def lsjy(
        self,
        symbol: str,
        adjust: str = "qfq",
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        **params: Any,
    ) -> Any:
        """A股历史交易数据：历史 K 线（日线与分钟线）。

        ``adjust`` 必填，取值 ``qfq``（前复权）/ ``hfq``（后复权），
        服务端不提供"不复权"选项。返回 9 字段：date/open/high/low/close、
        volume（单位：股）、amount（元）、outstanding_share、turnover（小数比率）。

        https://www.diyadata.cn/doc/lsjy.html
        """
        if adjust not in ("qfq", "hfq"):
            raise ValueError("adjust 必须为 'qfq' 或 'hfq'（服务端不支持不复权）")
        return self._request(
            "lsjy", symbol=symbol, adjust=adjust,
            start_date=start_date, end_date=end_date, **params,
        )

    def lhb(self, **params: Any) -> Any:
        """龙虎榜：每日龙虎榜席位与成交明细。

        https://www.diyadata.cn/doc/lhb.html
        """
        return self._request("lhb", **params)

    def cashflow(self, **params: Any) -> Any:
        """现金流量表：经营/投资/筹资活动现金流净额与期末现金余额。

        https://www.diyadata.cn/doc/cashflow.html
        """
        return self._request("cashflow", **params)

    def balancesheet(self, **params: Any) -> Any:
        """资产负债表：总资产、总负债、所有者权益与资产负债率。

        https://www.diyadata.cn/doc/balancesheet.html
        """
        return self._request("balancesheet", **params)
