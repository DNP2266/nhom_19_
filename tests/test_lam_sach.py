"""Cac ca kiem thu cho mo-dun lam sach du lieu va thong ke lam sach."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.ten_goi.cau_hinh import CauHinhDuAn
from src.ten_goi.lam_sach import (
    BoLamSachDuLieu,
    KetQuaThongKeLamSach,
    lam_sach,
    thong_ke_lam_sach,
)
from src.ten_goi.lop_co_so import (
    BuocLamSach,
    DuLieuRongError,
    GiaTriThieuToanBoError,
    ThieuCotError,
)


DUONG_DAN_MAU = (
    Path(__file__).resolve().parent / "du_lieu_mau" / "du_lieu_mau_lam_sach.csv"
)


def _doc_du_lieu_mau() -> pd.DataFrame:
    """Doc tep du lieu mau nho tu tests/du_lieu_mau de kiem thu."""
    return pd.read_csv(
        DUONG_DAN_MAU,
        keep_default_na=False,
        na_values=["", "NA", "N/A", "null", "NULL", "nan", "NaN"],
    )


def test_lam_sach_truong_hop_thuong() -> None:
    """Kiem tra lam_sach xu ly du lieu mau dung chuan va khong sua bang goc."""
    df_goc = _doc_du_lieu_mau()
    ban_chup = df_goc.copy(deep=True)

    df_sach = lam_sach(df_goc)

    assert df_goc.equals(ban_chup)
    assert len(df_sach) == 5
    assert pd.api.types.is_datetime64_any_dtype(df_sach["Date"])
    assert "Gio" in df_sach.columns
    assert int(df_sach.loc[0, "Gio"]) == 17
    assert df_sach.loc[1, "Vehicle_Type"] == "Bicycle"
    assert df_sach.loc[1, "make"] == "VOLKSWAGEN"
    assert df_sach.loc[2, "make"] == "MERCEDES"
    assert df_sach.loc[2, "Urban_or_Rural_Area"] == "Unknown"
    assert df_sach.loc[3, "Day_of_Week"] == "Friday"
    assert df_sach["Speed_limit"].isna().sum() == 0
    assert df_sach["Age_of_Vehicle"].isna().sum() == 0


def test_lam_sach_lap_lai_hai_lan_bang_nhau() -> None:
    """Kiem tra tinh luy dang: goi lam_sach hai lan tren cung df ra ket qua giong nhau."""
    df_goc = _doc_du_lieu_mau()
    ket_qua_1 = lam_sach(df_goc)
    ket_qua_2 = lam_sach(df_goc)
    assert ket_qua_1.equals(ket_qua_2)


def test_lam_sach_bang_rong() -> None:
    """Ca bien 1: bang dau vao rong phai phat ra DuLieuRongError."""
    df_rong = pd.DataFrame(columns=_doc_du_lieu_mau().columns)
    with pytest.raises(DuLieuRongError):
        lam_sach(df_rong)


def test_lam_sach_thieu_cot_bat_buoc() -> None:
    """Ca bien 2: bang thieu mot cot bat buoc phai phat ra ThieuCotError."""
    df_thieu_cot = _doc_du_lieu_mau().drop(columns=["Speed_limit"])
    with pytest.raises(ThieuCotError):
        lam_sach(df_thieu_cot)


def test_lam_sach_cot_toan_gia_tri_thieu() -> None:
    """Ca bien 3: cot bat buoc chi toan gia tri thieu phai phat ra GiaTriThieuToanBoError."""
    df_toan_na = _doc_du_lieu_mau()
    df_toan_na["Road_Type"] = np.nan
    with pytest.raises(GiaTriThieuToanBoError):
        lam_sach(df_toan_na)

    df_toan_an = _doc_du_lieu_mau()
    df_toan_an["Speed_limit"] = "Data missing or out of range"
    with pytest.raises(GiaTriThieuToanBoError):
        lam_sach(df_toan_an)


def test_thong_ke_lam_sach_bat_bien() -> None:
    """Kiem thu bat bien: so sanh thong_ke_lam_sach voi so lieu tinh tay tren tep mau."""
    df_truoc = _doc_du_lieu_mau()
    df_sau = lam_sach(df_truoc)

    thong_ke = thong_ke_lam_sach(df_truoc, df_sau)

    assert set(thong_ke.keys()) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }
    assert all(isinstance(v, int) for v in thong_ke.values())
    assert thong_ke == {
        "gia_tri_thieu": 5,
        "ban_ghi_trung": 1,
        "kieu_sai": 3,
        "danh_muc_chuan_hoa": 10,
    }


def test_thong_ke_lam_sach_bang_rong() -> None:
    """Kiem tra thong_ke_lam_sach bao loi khi bang dau vao rong."""
    df_sach = lam_sach(_doc_du_lieu_mau())
    df_rong = pd.DataFrame(columns=df_sach.columns)
    with pytest.raises(DuLieuRongError):
        thong_ke_lam_sach(df_rong, df_sach)


def test_thong_ke_lam_sach_thieu_cot() -> None:
    """Kiem tra thong_ke_lam_sach bao loi khi thieu cot bat buoc."""
    df_truoc = _doc_du_lieu_mau()
    df_sach = lam_sach(df_truoc).drop(columns=["Vehicle_Type"])
    with pytest.raises(ThieuCotError):
        thong_ke_lam_sach(df_truoc, df_sach)


def test_lam_sach_thay_nguong_tu_cau_hinh() -> None:
    """Kiem tra thay doi nguong trong cau hinh lam thay doi hanh vi ma khong sua ma."""
    cau_hinh_goc = CauHinhDuAn.tu_tep()
    du_lieu_ch = dict(cau_hinh_goc._du_lieu)
    lam_sach_ch = dict(du_lieu_ch["lam_sach"])
    cot_so_ch = dict(lam_sach_ch["cot_so"])
    cot_so_ch["Speed_limit"] = {
        "min": 40.0,
        "max": 100.0,
        "kieu": "int",
        "chien_luoc_dien": "median",
    }
    lam_sach_ch["cot_so"] = cot_so_ch
    du_lieu_ch["lam_sach"] = lam_sach_ch

    bo_lam_sach = BoLamSachDuLieu(CauHinhDuAn(du_lieu_ch))
    df_sach = bo_lam_sach.lam_sach(_doc_du_lieu_mau())
    assert (df_sach["Speed_limit"] >= 40).all()


def test_thiet_ke_huong_doi_tuong_bo_lam_sach() -> None:
    """Kiem tra cac phuong thuc dac biet, ke thua va quan he chua cua cac lop."""
    bo_lam_sach = BoLamSachDuLieu.tu_cau_hinh_mac_dinh()
    assert len(bo_lam_sach) == 4
    assert isinstance(bo_lam_sach[0], BuocLamSach)
    assert bo_lam_sach["chuan_hoa_danh_muc"].ten_buoc == "chuan_hoa_danh_muc"
    assert "BoLamSachDuLieu" in repr(bo_lam_sach)

    kq1 = KetQuaThongKeLamSach(5, 1, 3, 10)
    kq2 = KetQuaThongKeLamSach(5, 1, 3, 10)
    assert kq1 == kq2
    assert len(kq1) == 4
    assert kq1["kieu_sai"] == 3
    assert kq1.tong_so_xu_ly == 19
