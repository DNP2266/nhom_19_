"""Cac ca kiem thu cho mo-dun ve bieu do."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.ten_goi import lam_sach, nap_du_lieu, ve_bieu_do
from src.ten_goi.lop_co_so import (
    DuLieuRongError,
    GiaTriThieuToanBoError,
    ThieuCotError,
)


DUONG_DAN_MAU = (
    Path(__file__).resolve().parent / "du_lieu_mau" / "du_lieu_mau_lam_sach.csv"
)


def _tao_bang_sach_mau() -> pd.DataFrame:
    """Doc va lam sach du lieu mau phuc vu kiem thu ve bieu do."""
    return lam_sach(nap_du_lieu(DUONG_DAN_MAU))


def test_ve_bieu_do_truong_hop_thuong(tmp_path: Path) -> None:
    """Truong hop thuong: xuat du bon tep PNG hop le vao thu_muc_ra."""
    df_sach = _tao_bang_sach_mau()
    thu_muc_anh = tmp_path / "hinh"

    cac_tep = ve_bieu_do(df_sach, thu_muc_anh)

    assert len(cac_tep) == 4
    for tep in cac_tep:
        assert isinstance(tep, Path)
        assert tep.parent == thu_muc_anh
        assert tep.exists()
        assert tep.suffix == ".png"
        assert tep.stat().st_size > 1000


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Ca bien: ve bieu do voi bang rong phai phat ra DuLieuRongError."""
    df_sach = _tao_bang_sach_mau()
    df_rong = df_sach.iloc[0:0]
    with pytest.raises(DuLieuRongError):
        ve_bieu_do(df_rong, tmp_path / "hinh")


def test_ve_bieu_do_thieu_cot(tmp_path: Path) -> None:
    """Ca bien: thieu cot phuc vu ve bieu do phat ra ThieuCotError."""
    df_sach = _tao_bang_sach_mau().drop(columns=["Gio"])
    with pytest.raises(ThieuCotError):
        ve_bieu_do(df_sach, tmp_path / "hinh")


def test_ve_bieu_do_cot_toan_gia_tri_thieu(tmp_path: Path) -> None:
    """Ca bien: mot cot ve bieu do toan gia tri thieu phat ra GiaTriThieuToanBoError."""
    df_sach = _tao_bang_sach_mau()
    df_sach["Day_of_Week"] = np.nan
    with pytest.raises(GiaTriThieuToanBoError):
        ve_bieu_do(df_sach, tmp_path / "hinh")
