"""Cac ca kiem thu cho mo-dun phan tich va tra loi cau hoi."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.ten_goi import lam_sach, nap_du_lieu, tong_hop, tra_loi_cau_hoi
from src.ten_goi.lop_co_so import (
    DuLieuRongError,
    GiaTriThieuToanBoError,
    LoiPhanTichError,
    ThieuCotError,
)
from src.ten_goi.phan_tich import BoPhanTichTaiNan


DUONG_DAN_MAU = (
    Path(__file__).resolve().parent / "du_lieu_mau" / "du_lieu_mau_lam_sach.csv"
)


def _tao_bang_sach_mau() -> pd.DataFrame:
    """Doc va lam sach bang du lieu mau nho phuc vu kiem thu phan tich."""
    return lam_sach(nap_du_lieu(DUONG_DAN_MAU))


def test_tong_hop_truong_hop_thuong() -> None:
    """Truong hop thuong: tong_hop theo Road_Type tinh dung so ban ghi va ty le."""
    df_sach = _tao_bang_sach_mau()
    bang = tong_hop(df_sach, ["Road_Type"])

    assert not bang.empty
    assert "so_ban_ghi" in bang.columns
    assert "ty_le_phan_tram" in bang.columns
    assert int(bang["so_ban_ghi"].sum()) == len(df_sach)
    assert pytest.approx(float(bang["ty_le_phan_tram"].sum()), abs=0.2) == 100.0


def test_tong_hop_bang_rong() -> None:
    """Ca bien: tong_hop voi bang rong phai phat ra DuLieuRongError."""
    df_sach = _tao_bang_sach_mau()
    df_rong = df_sach.iloc[0:0]
    with pytest.raises(DuLieuRongError):
        tong_hop(df_rong, ["Road_Type"])


def test_tong_hop_thieu_cot() -> None:
    """Ca bien: tong_hop voi cot nhom khong ton tai phai phat ra ThieuCotError."""
    df_sach = _tao_bang_sach_mau()
    with pytest.raises(ThieuCotError):
        tong_hop(df_sach, ["Cot_Khong_Ton_Tai"])


def test_tong_hop_theo_rong() -> None:
    """Ca bien: danh sach cot nhom rong phai phat ra LoiPhanTichError."""
    df_sach = _tao_bang_sach_mau()
    with pytest.raises(LoiPhanTichError):
        tong_hop(df_sach, [])


def test_tra_loi_cau_hoi_truong_hop_thuong() -> None:
    """Truong hop thuong: tra_loi_cau_hoi tra ve du cac khoa so lieu va nhan nhom."""
    df_sach = _tao_bang_sach_mau()
    ket_qua = tra_loi_cau_hoi(df_sach)

    assert isinstance(ket_qua, dict)
    assert len(ket_qua) >= 3
    assert ket_qua["gio_cao_diem_nhat"] == 17
    assert "loai_duong_tap_trung_cao_nhat" in ket_qua
    assert "phuong_tien_tap_trung_cao_nhat" in ket_qua


def test_tra_loi_cau_hoi_thieu_cot() -> None:
    """Ca bien: thieu cot bat buoc khi tra loi cau hoi phat ra ThieuCotError."""
    df_sach = _tao_bang_sach_mau().drop(columns=["Road_Type"])
    with pytest.raises(ThieuCotError):
        tra_loi_cau_hoi(df_sach)


def test_tra_loi_cau_hoi_cot_toan_gia_tri_thieu() -> None:
    """Ca bien: cot phan tich chi toan gia tri thieu phat ra GiaTriThieuToanBoError."""
    df_sach = _tao_bang_sach_mau()
    df_sach["Vehicle_Type"] = np.nan
    with pytest.raises(GiaTriThieuToanBoError):
        tra_loi_cau_hoi(df_sach)


def test_chi_so_tap_trung_vector_hoa() -> None:
    """Kiem tra phep tinh chi so tap trung NumPy cho truong hop tap trung tuyet doi."""
    mang_tap_trung = np.zeros(24, dtype=float)
    mang_tap_trung[17] = 100.0
    chi_so = BoPhanTichTaiNan.tinh_chi_so_tap_trung(mang_tap_trung, so_gio_cao_diem=4)

    assert chi_so["ty_le_top_k_phan_tram"] == 100.0
    assert chi_so["chi_so_hhi"] == 1.0
