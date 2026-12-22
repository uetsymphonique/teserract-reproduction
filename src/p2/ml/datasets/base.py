"""Giao diện chung cho mọi tập dữ liệu nhận biết thời gian.

Vì sao cần file này. Trước đây `android.Dataset` và `ember.EmberData` là hai
lớp **rời nhau** cùng mang bộ ba `(X, y, t)`. `experiment.run()` nhận được cả
hai chỉ nhờ duck typing — không có gì bảo đảm điều đó còn đúng sau một lần
sửa, và không có chỗ nào ghi lại rằng đó là một hợp đồng.

Hậu quả đo được: trong exp10 tôi phải tự viết `dataclasses.replace(ds, t=…)`
và một hàm cắt tập con ngay trong script thực nghiệm. Cả hai **chỉ chạy được
với `Dataset`**. Hai thao tác ấy (`subset`, `with_timestamps`) là nguyên thuỷ
chung của mọi tập dữ liệu theo thời gian, nên chúng thuộc về đây.

`TimeAwareDataset` là `Protocol`, không phải lớp cơ sở: các tập dữ liệu không
nên bị buộc kế thừa, chỉ cần thoả hợp đồng. Nhờ vậy `ember.EmberData` thoả mà
không phải sửa cây kế thừa, và một tập của P3 (MaMaDroid, MalScan, RAMDA) chỉ
cần có đúng bốn thuộc tính là dùng được ngay với `experiment.run`.
"""
from __future__ import annotations

import dataclasses
from typing import Protocol, TypeVar, runtime_checkable

import numpy as np

__all__ = ["TimeAwareDataset", "subset", "with_timestamps", "time_order"]


@runtime_checkable
class TimeAwareDataset(Protocol):
    """Hợp đồng tối thiểu để `experiment.run` chạy được trên một tập dữ liệu.

    `X` ma trận đặc trưng (thưa hoặc đặc), `y` nhãn nhị phân, `t` dấu thời
    gian cùng độ dài với `y`. `name` chỉ dùng để ghi nhật ký và đặt tên file
    kết quả — nó là một phần của hợp đồng vì mọi tạo tác truy xuất nguồn gốc
    đều cần biết dữ liệu đến từ đâu.
    """

    X: object
    y: np.ndarray
    t: np.ndarray
    name: str

    def __len__(self) -> int: ...


D = TypeVar("D")


def _rename(ds, changes: dict, suffix: str | None) -> None:
    """Đặt lại `name`, nhưng chỉ khi nó là field thật của dataclass.

    `ember.EmberData` phơi `name` qua property (dẫn xuất từ `release`), nên
    `dataclasses.replace` sẽ báo lỗi nếu truyền vào. Im lặng bỏ qua ở đây là
    đúng: tên dẫn xuất tự khớp theo trường gốc.
    """
    if not suffix:
        return
    fields = {f.name for f in dataclasses.fields(ds)}
    if "name" in fields:
        changes["name"] = f"{ds.name}/{suffix}"


def subset(ds: D, idx, *, suffix: str | None = None) -> D:
    """Cắt theo HÀNG, trả về cùng kiểu với `ds`.

    `idx` là mặt nạ boolean hoặc mảng chỉ số. Tên đặc trưng được **giữ
    nguyên**: cắt hàng không đụng tới cột, nên đánh rơi chúng là sai (và tốn
    một lần đọc lại 2,66 triệu chuỗi nếu sau đó có ai hỏi tới).
    """
    if not dataclasses.is_dataclass(ds):
        raise TypeError(f"subset cần một dataclass, nhận {type(ds).__name__}")
    idx = np.asarray(idx)
    changes = {"X": ds.X[idx], "y": ds.y[idx], "t": ds.t[idx]}
    _rename(ds, changes, suffix)
    return dataclasses.replace(ds, **changes)


def with_timestamps(ds: D, t: np.ndarray, *, suffix: str | None = None) -> D:
    """Thay trục thời gian, giữ nguyên X và y.

    Đây là thao tác trung tâm của exp10: cùng một tập mẫu, hai cột thời gian
    khác nhau (`dex_date` và `vt_scan_date`), cả hai đều thoả C1.
    """
    if not dataclasses.is_dataclass(ds):
        raise TypeError(f"with_timestamps cần dataclass, nhận {type(ds).__name__}")
    t = np.asarray(t)
    if len(t) != len(ds.y):
        raise ValueError(f"t dài {len(t)} nhưng y dài {len(ds.y)}")
    changes = {"t": t}
    _rename(ds, changes, suffix)
    return dataclasses.replace(ds, **changes)


def time_order(ds: TimeAwareDataset) -> np.ndarray:
    """Chỉ số sắp xếp mẫu theo thời gian tăng dần (ổn định)."""
    return np.argsort(ds.t, kind="stable")
