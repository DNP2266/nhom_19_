"""Diem vao duy nhat de chay quy trinh phan tich du lieu tai nan giao thong."""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
import platform
import random
import sys
import time
from typing import Any

import numpy as np
import pandas as pd

from src.ten_goi.bieu_do import BoVeBieuDo
from src.ten_goi.cau_hinh import CauHinhDuAn, THU_MUC_GOC
from src.ten_goi.lam_sach import BoLamSachDuLieu
from src.ten_goi.lop_co_so import LoiDuAnError, TepKhongTonTaiError
from src.ten_goi.nap import BoHopNhatNguon, BoNapParquet
from src.ten_goi.phan_tich import BoPhanTichTaiNan


CAC_GIAI_DOAN = ("nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca")


def _duong_dan_tuong_doi(duong_dan: str | Path) -> Path:
    """Chuyen duong dan tuong doi trong cau hinh thanh Path tinh tu goc du an."""
    tep = Path(duong_dan)
    if tep.is_absolute():
        return tep
    return THU_MUC_GOC / tep


def _chuan_hoa_duong_dan_bao_cao(duong_dan: Path) -> str:
    """Tra ve chuoi duong dan tuong doi dung dau gach cheo xuoi cho tom_tat.json."""
    try:
        return duong_dan.resolve().relative_to(THU_MUC_GOC.resolve()).as_posix()
    except ValueError:
        return duong_dan.as_posix()


def _thiet_lap_nhat_ky(tep_nhat_ky: Path) -> logging.Logger:
    """Cau hinh logger ghi chi tiet ra tep nhat_ky.log ma khong in ra stdout."""
    tep_nhat_ky.parent.mkdir(parents=True, exist_ok=True)
    logger_goc = logging.getLogger("src.ten_goi")
    logger_goc.setLevel(logging.INFO)
    logger_goc.propagate = False

    for bo_xu_ly in list(logger_goc.handlers):
        logger_goc.removeHandler(bo_xu_ly)
        bo_xu_ly.close()

    bo_xu_ly_tep = logging.FileHandler(tep_nhat_ky, mode="w", encoding="utf-8")
    dinh_dang = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    bo_xu_ly_tep.setFormatter(dinh_dang)
    logger_goc.addHandler(bo_xu_ly_tep)
    return logger_goc


def _ghi_json(tep: Path, du_lieu: dict[str, Any]) -> None:
    """Ghi tu dien ra tep JSON ma hoa UTF-8."""
    tep.parent.mkdir(parents=True, exist_ok=True)
    with tep.open("w", encoding="utf-8") as f:
        json.dump(du_lieu, f, ensure_ascii=False, indent=2)


def _doc_json_neu_co(tep: Path) -> dict[str, Any]:
    """Doc tep JSON neu ton tai, nguoc lai tra ve tu dien rong."""
    if not tep.exists():
        return {}
    with tep.open("r", encoding="utf-8") as f:
        noi_dung = json.load(f)
    return noi_dung if isinstance(noi_dung, dict) else {}


def _chay_nap(
    cau_hinh: CauHinhDuAn,
    logger: logging.Logger,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Thuc thi giai doan nap va hop nhat hai nguon du lieu tho."""
    logger.info("Bat dau giai doan: nap")
    bo_hop_nhat = BoHopNhatNguon(cau_hinh)
    df_hop_nhat = bo_hop_nhat.nap_va_hop_nhat()
    thong_ke_nap = bo_hop_nhat.thong_ke_hop_nhat

    duong_dan_ch = cau_hinh.cau_hinh_duong_dan
    nap_ch = cau_hinh.cau_hinh_nap
    thu_muc_interim = _duong_dan_tuong_doi(
        duong_dan_ch.get("thu_muc_trung_gian", "data/interim")
    )
    thu_muc_interim.mkdir(parents=True, exist_ok=True)

    tep_hop_nhat = _duong_dan_tuong_doi(
        nap_ch.get("tep_trung_gian_hop_nhat", "data/interim/du_lieu_hop_nhat.parquet")
    )
    tep_hop_nhat.parent.mkdir(parents=True, exist_ok=True)
    df_hop_nhat.to_parquet(tep_hop_nhat, index=False)

    _ghi_json(thu_muc_interim / "thong_ke_nap.json", thong_ke_nap)
    so_dong_tong_vao = (
        thong_ke_nap["so_dong_tai_nan"] + thong_ke_nap["so_dong_phuong_tien"]
    )
    so_dong_khong_khop = (
        thong_ke_nap["so_dong_khong_khop_tai_nan"]
        + thong_ke_nap["so_dong_khong_khop_phuong_tien"]
    )
    logger.info(
        "Ket thuc giai doan nap: dong_tai_nan=%d, dong_phuong_tien=%d, "
        "dong_vao_tong=%d, dong_ra=%d, dong_khong_khop_bi_loai=%d "
        "(ly do: khoa Accident_Index khong khop giua 2 nguon)",
        thong_ke_nap["so_dong_tai_nan"],
        thong_ke_nap["so_dong_phuong_tien"],
        so_dong_tong_vao,
        thong_ke_nap["so_dong_sau_hop_nhat"],
        so_dong_khong_khop,
    )
    print("[xong] nap")
    return df_hop_nhat, thong_ke_nap


def _chay_lam_sach(
    cau_hinh: CauHinhDuAn,
    logger: logging.Logger,
    df_tho: pd.DataFrame | None = None,
) -> tuple[pd.DataFrame, dict[str, int], int]:
    """Thuc thi giai doan lam sach du lieu va thong ke bon loai khuyet tat."""
    logger.info("Bat dau giai doan: lam-sach")
    duong_dan_ch = cau_hinh.cau_hinh_duong_dan
    nap_ch = cau_hinh.cau_hinh_nap
    thu_muc_interim = _duong_dan_tuong_doi(
        duong_dan_ch.get("thu_muc_trung_gian", "data/interim")
    )

    if df_tho is None:
        tep_hop_nhat = _duong_dan_tuong_doi(
            nap_ch.get(
                "tep_trung_gian_hop_nhat",
                "data/interim/du_lieu_hop_nhat.parquet",
            )
        )
        if not tep_hop_nhat.exists():
            raise TepKhongTonTaiError(
                f"Chua co du lieu hop nhat '{tep_hop_nhat}'. "
                "Hay chay '--giai-doan nap' truoc."
            )
        df_tho = BoNapParquet(tep_hop_nhat).doc()

    so_dong_tho = int(len(df_tho))
    bo_lam_sach = BoLamSachDuLieu(cau_hinh)
    df_sach = bo_lam_sach.lam_sach(df_tho)
    thong_ke = bo_lam_sach.thong_ke(df_tho, df_sach)
    so_dong_sach = int(len(df_sach))
    so_dong_bi_loai = so_dong_tho - so_dong_sach

    tep_sach = _duong_dan_tuong_doi(
        duong_dan_ch.get("du_lieu_sach", "data/processed/du_lieu_sach.parquet")
    )
    tep_sach.parent.mkdir(parents=True, exist_ok=True)
    df_sach.to_parquet(tep_sach, index=False)

    _ghi_json(
        thu_muc_interim / "thong_ke_lam_sach.json",
        {
            "so_dong_tho": so_dong_tho,
            "so_dong_sach": so_dong_sach,
            "thong_ke_lam_sach": thong_ke,
        },
    )

    logger.info(
        "Ket thuc giai doan lam-sach: vao=%d, ra=%d, bi_loai=%d "
        "(ly do: ban ghi trung khoa Accident_Index + Vehicle_Reference); "
        "chi_so=%s",
        so_dong_tho,
        so_dong_sach,
        so_dong_bi_loai,
        thong_ke,
    )
    print("[xong] lam-sach")
    return df_sach, thong_ke, so_dong_tho


def _tai_du_lieu_sach_neu_can(
    cau_hinh: CauHinhDuAn,
    df_sach: pd.DataFrame | None,
) -> pd.DataFrame:
    """Doc tep du_lieu_sach.parquet neu chua co DataFrame trong bo nho."""
    if df_sach is not None:
        return df_sach
    tep_sach = _duong_dan_tuong_doi(
        cau_hinh.cau_hinh_duong_dan.get(
            "du_lieu_sach",
            "data/processed/du_lieu_sach.parquet",
        )
    )
    if not tep_sach.exists():
        raise TepKhongTonTaiError(
            f"Chua co du lieu sach '{tep_sach}'. "
            "Hay chay '--giai-doan lam-sach' truoc."
        )
    return BoNapParquet(tep_sach).doc()


def _chay_phan_tich(
    cau_hinh: CauHinhDuAn,
    logger: logging.Logger,
    df_sach: pd.DataFrame | None = None,
) -> tuple[dict[str, object], list[Path]]:
    """Thuc thi giai doan phan tich, tra loi cau hoi va xuat cac bang CSV."""
    logger.info("Bat dau giai doan: phan-tich")
    du_lieu = _tai_du_lieu_sach_neu_can(cau_hinh, df_sach)
    so_dong_vao = int(len(du_lieu))

    duong_dan_ch = cau_hinh.cau_hinh_duong_dan
    thu_muc_bang = _duong_dan_tuong_doi(
        duong_dan_ch.get("thu_muc_bang", "ket_qua/bang")
    )
    thu_muc_interim = _duong_dan_tuong_doi(
        duong_dan_ch.get("thu_muc_trung_gian", "data/interim")
    )

    bo_phan_tich = BoPhanTichTaiNan(cau_hinh)
    ket_qua = bo_phan_tich.tra_loi_cau_hoi(du_lieu)
    cac_bang = bo_phan_tich.xuat_cac_bang_ket_qua(du_lieu, thu_muc_bang)

    _ghi_json(
        thu_muc_interim / "ket_qua_phan_tich.json",
        {
            "ket_qua": ket_qua,
            "bang": [_chuan_hoa_duong_dan_bao_cao(p) for p in cac_bang],
        },
    )

    logger.info(
        "Ket thuc giai doan phan-tich: vao=%d, ra=%d, bi_loai=0 "
        "(ly do: giu nguyen tap sach de tong hop); so_bang=%d",
        so_dong_vao,
        so_dong_vao,
        len(cac_bang),
    )
    print("[xong] phan-tich")
    return ket_qua, cac_bang


def _chay_bieu_do(
    cau_hinh: CauHinhDuAn,
    logger: logging.Logger,
    df_sach: pd.DataFrame | None = None,
) -> list[Path]:
    """Thuc thi giai doan ve bieu do va xuat cac tep PNG."""
    logger.info("Bat dau giai doan: bieu-do")
    du_lieu = _tai_du_lieu_sach_neu_can(cau_hinh, df_sach)
    so_dong_vao = int(len(du_lieu))

    duong_dan_ch = cau_hinh.cau_hinh_duong_dan
    thu_muc_hinh = _duong_dan_tuong_doi(
        duong_dan_ch.get("thu_muc_hinh", "ket_qua/hinh")
    )
    bo_ve = BoVeBieuDo(cau_hinh=cau_hinh, bo_phan_tich=BoPhanTichTaiNan(cau_hinh))
    cac_hinh = bo_ve.ve_tat_ca(du_lieu, thu_muc_hinh)

    logger.info(
        "Ket thuc giai doan bieu-do: vao=%d, ra=%d, bi_loai=0, so_hinh=%d",
        so_dong_vao,
        so_dong_vao,
        len(cac_hinh),
    )
    print("[xong] bieu-do")
    return cac_hinh


def _cap_nhat_tom_tat(
    cau_hinh: CauHinhDuAn,
    thoi_gian_chay_giay: float,
    so_dong_tho: int | None = None,
    so_dong_sach: int | None = None,
    thong_ke_lam_sach: dict[str, int] | None = None,
    ket_qua: dict[str, object] | None = None,
    cac_hinh: list[Path] | None = None,
    cac_bang: list[Path] | None = None,
) -> Path:
    """Tong hop va ghi tep ket_qua/tom_tat.json theo dung khuon muc 5.4."""
    duong_dan_ch = cau_hinh.cau_hinh_duong_dan
    thu_muc_interim = _duong_dan_tuong_doi(
        duong_dan_ch.get("thu_muc_trung_gian", "data/interim")
    )

    thong_tin_ls = _doc_json_neu_co(thu_muc_interim / "thong_ke_lam_sach.json")
    thong_tin_pt = _doc_json_neu_co(thu_muc_interim / "ket_qua_phan_tich.json")

    if so_dong_tho is None:
        so_dong_tho = int(thong_tin_ls.get("so_dong_tho", 0))
    if so_dong_sach is None:
        so_dong_sach = int(thong_tin_ls.get("so_dong_sach", 0))
    if thong_ke_lam_sach is None:
        thong_ke_lam_sach = dict(
            thong_tin_ls.get(
                "thong_ke_lam_sach",
                {
                    "gia_tri_thieu": 0,
                    "ban_ghi_trung": 0,
                    "kieu_sai": 0,
                    "danh_muc_chuan_hoa": 0,
                },
            )
        )
    if ket_qua is None:
        ket_qua = dict(thong_tin_pt.get("ket_qua", {}))

    if cac_bang is not None:
        ds_bang = [_chuan_hoa_duong_dan_bao_cao(p) for p in cac_bang]
    else:
        ds_bang = list(thong_tin_pt.get("bang", []))

    if cac_hinh is not None:
        ds_hinh = [_chuan_hoa_duong_dan_bao_cao(p) for p in cac_hinh]
    else:
        thu_muc_hinh = _duong_dan_tuong_doi(
            duong_dan_ch.get("thu_muc_hinh", "ket_qua/hinh")
        )
        ds_hinh = (
            [
                _chuan_hoa_duong_dan_bao_cao(p)
                for p in sorted(thu_muc_hinh.glob("*.png"))
            ]
            if thu_muc_hinh.exists()
            else []
        )

    tom_tat = {
        "nhom": str(cau_hinh["nhom"]),
        "thanh_vien": list(cau_hinh["thanh_vien"]),
        "cau_hoi": str(cau_hinh["cau_hoi"]).strip(),
        "nguon_du_lieu": cau_hinh.nguon_du_lieu,
        "so_dong_tho": int(so_dong_tho),
        "so_dong_sach": int(so_dong_sach),
        "thong_ke_lam_sach": thong_ke_lam_sach,
        "ket_qua": ket_qua,
        "hinh": ds_hinh,
        "bang": ds_bang,
        "seed": cau_hinh.seed,
        "phien_ban_python": platform.python_version(),
        "thoi_gian_chay_giay": round(float(thoi_gian_chay_giay), 2),
    }

    tep_tom_tat = _duong_dan_tuong_doi(
        duong_dan_ch.get("tep_tom_tat", "ket_qua/tom_tat.json")
    )
    _ghi_json(tep_tom_tat, tom_tat)
    return tep_tom_tat


def phan_tich_tham_so(argv: list[str] | None = None) -> argparse.Namespace:
    """Phan tich tham so dong lenh cho chuong trinh chinh."""
    bo_phan_tich = argparse.ArgumentParser(
        description="Chuong trinh phan tich du lieu tai nan giao thong va phuong tien (UK)."
    )
    bo_phan_tich.add_argument(
        "--giai-doan",
        required=True,
        choices=CAC_GIAI_DOAN,
        help="Giai doan can chay: nap, lam-sach, phan-tich, bieu-do, hoac tat-ca.",
    )
    bo_phan_tich.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Duong dan toi tep cau hinh YAML (mac dinh: cau_hinh.yaml).",
    )
    return bo_phan_tich.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Ham dieu phoi chinh chay quy trinh theo tham so dong lenh."""
    thoi_diem_bat_dau = time.perf_counter()
    tham_so = phan_tich_tham_so(argv)

    logger: logging.Logger | None = None
    try:
        cau_hinh = CauHinhDuAn.tu_tep(tham_so.cau_hinh)
        random.seed(cau_hinh.seed)
        np.random.seed(cau_hinh.seed)

        tep_nhat_ky = _duong_dan_tuong_doi(
            cau_hinh.cau_hinh_duong_dan.get("tep_nhat_ky", "ket_qua/nhat_ky.log")
        )
        logger = _thiet_lap_nhat_ky(tep_nhat_ky)
        logger.info(
            "Khoi dong chuong trinh: giai_doan=%s, cau_hinh=%s, seed=%d",
            tham_so.giai_doan,
            tham_so.cau_hinh,
            cau_hinh.seed,
        )

        df_hop_nhat: pd.DataFrame | None = None
        df_sach: pd.DataFrame | None = None
        so_dong_tho: int | None = None
        so_dong_sach: int | None = None
        thong_ke_ls: dict[str, int] | None = None
        ket_qua_pt: dict[str, object] | None = None
        cac_bang: list[Path] | None = None
        cac_hinh: list[Path] | None = None

        giai_doan = tham_so.giai_doan
        if giai_doan in ("nap", "tat-ca"):
            df_hop_nhat, _ = _chay_nap(cau_hinh, logger)
            so_dong_tho = int(len(df_hop_nhat))

        if giai_doan in ("lam-sach", "tat-ca"):
            df_sach, thong_ke_ls, so_dong_tho = _chay_lam_sach(
                cau_hinh, logger, df_tho=df_hop_nhat
            )
            so_dong_sach = int(len(df_sach))

        if giai_doan in ("phan-tich", "tat-ca"):
            ket_qua_pt, cac_bang = _chay_phan_tich(
                cau_hinh, logger, df_sach=df_sach
            )

        if giai_doan in ("bieu-do", "tat-ca"):
            cac_hinh = _chay_bieu_do(cau_hinh, logger, df_sach=df_sach)

        thoi_gian_chay = time.perf_counter() - thoi_diem_bat_dau
        if giai_doan in ("phan-tich", "bieu-do", "tat-ca"):
            _cap_nhat_tom_tat(
                cau_hinh=cau_hinh,
                thoi_gian_chay_giay=thoi_gian_chay,
                so_dong_tho=so_dong_tho,
                so_dong_sach=so_dong_sach,
                thong_ke_lam_sach=thong_ke_ls,
                ket_qua=ket_qua_pt,
                cac_hinh=cac_hinh,
                cac_bang=cac_bang,
            )

        logger.info("Hoan tat thanh cong trong %.2f giay.", thoi_gian_chay)
        return 0

    except LoiDuAnError as err:
        if logger is not None:
            logger.error("Loi du an: %s", err)
        print(f"[loi] {err}", file=sys.stderr)
        return 1
    except Exception as err:
        if logger is not None:
            logger.error("Loi khong mong doi: %s", err)
        print(f"[loi] Gap loi trong qua trinh chay: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
