
"""Klien BPS Web API. Key tidak pernah ditampilkan atau dicatat."""

import logging
import os
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

import requests
import streamlit as st
from urllib3.util.retry import Retry

BASE = "https://webapi.bps.go.id/v1/api/list/model"

logging.getLogger("urllib3").setLevel(logging.ERROR)


class BPSError(Exception):
    pass


# Konfigurasi koneksi API
_session = requests.Session()
_session.headers["User-Agent"] = "Mozilla/5.0"

_retry = Retry(
    total=2,
    connect=2,
    read=1,
    status=2,
    backoff_factor=0.5,
    backoff_max=3,
    status_forcelist=[500, 502, 503, 504],
    allowed_methods=["GET"],
    respect_retry_after_header=False,
    raise_on_status=False,
)

_adapter = requests.adapters.HTTPAdapter(
    pool_connections=4,
    pool_maxsize=4,
    max_retries=_retry,
)

_session.mount("https://", _adapter)


def _get(model, **params):
    # Mengambil API key tanpa menampilkannya
    try:
        key = os.environ.get("BPS_API_KEY") or st.secrets["BPS_API_KEY"]
    except Exception:
        raise BPSError(
            "BPS_API_KEY belum diisi di .streamlit/secrets.toml"
        ) from None

    if not key:
        raise BPSError("BPS_API_KEY kosong.")

    path = "/".join(f"{k}/{v}" for k, v in params.items())
    url = f"{BASE}/{model}/{path}/key/{key}/"

    try:
        response = _session.get(
            url,
            timeout=(5, 15),
        )

        response.raise_for_status()
        result = response.json()

    except requests.Timeout:
        raise BPSError(
            "Permintaan ke BPS melewati batas waktu."
        ) from None

    except requests.HTTPError as e:
        status = e.response.status_code if e.response is not None else "unknown"
        raise BPSError(
            f"Server BPS memberikan HTTP {status}."
        ) from None

    except requests.RequestException as e:
        raise BPSError(
            f"Gagal menghubungi BPS ({type(e).__name__})."
        ) from None

    except ValueError:
        raise BPSError(
            "Respons BPS bukan JSON yang valid."
        ) from None

    if result.get("status") != "OK":
        raise BPSError(
            "BPS menolak permintaan; periksa API key atau parameter."
        )

    return result


@lru_cache(maxsize=None)
def listing(model, **params):
    def page(number):
        result = _get(model, **params, page=number)

        if result.get("data-availability") != "available":
            return {"pages": 1}, []

        meta, rows = result["data"]
        return meta, rows

    meta, rows = page(1)

    total_pages = int(meta.get("pages", 1))

    # Hindari terlalu banyak koneksi sekaligus
    if total_pages > 1:
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = pool.map(
                page,
                range(2, total_pages + 1)
            )

            for _, items in results:
                rows.extend(items)

    return rows


@lru_cache(maxsize=256)
def data(domain, var, th):
    return _get(
        "data",
        domain=domain,
        var=var,
        th=th,
    )
