"""Cac ca kiem thu cho mo-dun nap du lieu va hop nhat nhieu nguon."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.ten_goi import nap_du_lieu
from src.ten_goi.cau_hinh import CauHinhDuAn
from src.ten_goi.lop_co_so import (
    BoNapDuLieu,
    DuLieuRongError,
    LoiNapDuLieuError,
    TepKhongTonTaiError,
    ThieuCotError,
)
from src.ten_goi.nap import BoHopNhatNguon, BoNapCsv, BoNapJson


THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def test_nap_du_lieu_csv_hop_le() -> None:
    """Truong hop thuong: doc tep CSV mau nho va tra ve DataFrame day du."""
    df = nap_du_lieu(THU_MUC_MAU / "du_lieu_mau_tai_nan.csv")
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 4
    assert "Accident_Index" in df.columns
    assert "Road_Type" in df.columns


def test_nap_du_lieu_json_hop_le(tmp_path: Path) -> None:
    """Kiem tra lop con BoNapJson doc duoc tep JSON qua nap_du_lieu."""
    tep_json = tmp_path / "mau.json"
    tep_json.write_text(
        '[{"Accident_Index": "A1", "Road_Type": "Roundabout"}]',
        encoding="utf-8",
    )
    bo_nap = BoNapJson(tep_json)
    assert isinstance(bo_nap, BoNapDuLieu)
    df = nap_du_lieu(tep_json)
    assert len(df) == 1
    assert df.loc[0, "Road_Type"] == "Roundabout"


def test_nap_du_lieu_tep_khong_ton_tai(tmp_path: Path) -> None:
    """Ca bien: duong dan khong ton tai phai phat ra TepKhongTonTaiError."""
    with pytest.raises(TepKhongTonTaiError):
        nap_du_lieu(tmp_path / "khong_ton_tai.csv")


def test_nap_du_lieu_tep_rong(tmp_path: Path) -> None:
    """Ca bien: tep CSV chi co dong tieu de hoac rong han phat ra DuLieuRongError."""
    tep_chi_tieu_de = tmp_path / "rong_dong.csv"
    tep_chi_tieu_de.write_text("Accident_Index,Road_Type\n", encoding="utf-8")
    with pytest.raises(DuLieuRongError):
        nap_du_lieu(tep_chi_tieu_de)


def test_nap_du_lieu_duoi_khong_ho_tro(tmp_path: Path) -> None:
    """Ca bien: dinh dang tep khong ho tro phai phat ra LoiNapDuLieuError."""
    tep_la = tmp_path / "du_lieu.txt"
    tep_la.write_text("abc", encoding="utf-8")
    with pytest.raises(LoiNapDuLieuError):
        nap_du_lieu(tep_la)


def test_hop_nhat_nguon_xu_ly_khoa_khong_khop() -> None:
    """Kiem tra BoHopNhatNguon dem dung khoa khong khop va hop nhat dung so dong."""
    cau_hinh = CauHinhDuAn.tu_tep()
    bo_tn = BoNapCsv(THU_MUC_MAU / "du_lieu_mau_tai_nan.csv")
    bo_pt = BoNapCsv(THU_MUC_MAU / "du_lieu_mau_phuong_tien.csv")
    bo_hop_nhat = BoHopNhatNguon(
        cau_hinh=cau_hinh,
        bo_nap_tai_nan=bo_tn,
        bo_nap_phuong_tien=bo_pt,
    )

    df_gop = bo_hop_nhat.nap_va_hop_nhat()
    tk = bo_hop_nhat.thong_ke_hop_nhat

    assert len(bo_hop_nhat) == 2
    assert len(df_gop) == 3
    assert "Year" in df_gop.columns
    assert "Year_x" not in df_gop.columns
    assert tk["khoa_khong_khop_tai_nan"] == 1
    assert tk["khoa_khong_khop_phuong_tien"] == 1

    df_thieu = df_gop.drop(columns=["Accident_Index"])
    with pytest.raises(ThieuCotError):
        bo_hop_nhat.hop_nhat(df_thieu, bo_pt.doc())
