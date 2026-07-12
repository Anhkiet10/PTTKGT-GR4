"""
utils/logger.py

Logger đơn giản dùng chung cho toàn bộ dự án, in ra console kèm timestamp.
"""

from __future__ import annotations

import datetime


class Logger:
    """Logger tối giản — có thể thay bằng `logging` chuẩn của Python nếu cần
    mở rộng (ghi file, mức độ log, v.v.)."""

    @staticmethod
    def _timestamp() -> str:
        return datetime.datetime.now().strftime("%H:%M:%S")

    @classmethod
    def info(cls, message: str) -> None:
        print(f"[{cls._timestamp()}] [INFO] {message}")

    @classmethod
    def warning(cls, message: str) -> None:
        print(f"[{cls._timestamp()}] [WARN] {message}")

    @classmethod
    def error(cls, message: str) -> None:
        print(f"[{cls._timestamp()}] [ERROR] {message}")

    @classmethod
    def section(cls, title: str) -> None:
        line = "=" * 60
        print(f"\n{line}\n{title}\n{line}")
