
import pandas as pd

from src.ten_goi.lam_sach import (
    GiaTriThieu,
    ChuanHoaDanhMuc,
    XuLyBanGhiTrung,
    ChuanHoaKieuDuLieu,
    BoLamSachDuLieu
)


def test_gia_tri_thieu():
    df = pd.DataFrame({
        'Tuoi': [20, None, 30],
        'Loai': ['A', None, 'B']
    })

    ket_qua = GiaTriThieu().xu_ly(df)

    assert ket_qua.isnull().sum().sum() == 0


def test_chuan_hoa_danh_muc():
    df = pd.DataFrame({
        'Loai': [' Serious ', ' Slight ', 'Fatal']
    })

    ket_qua = ChuanHoaDanhMuc().xu_ly(df)

    assert ket_qua['Loai'][0] == 'Serious'
    assert ket_qua['Loai'][1] == 'Slight'


def test_ban_ghi_trung():
    df = pd.DataFrame({
        'ID': [1, 2, 2, 3]
    })

    ket_qua = XuLyBanGhiTrung().xu_ly(df)

    assert len(ket_qua) == 3


def test_chuan_hoa_kieu():
    df = pd.DataFrame({
        'ID': ['1', '2', '3']
    })

    ket_qua = ChuanHoaKieuDuLieu().xu_ly(
        df, {'ID': 'int'}
    )

    assert ket_qua['ID'].dtype == 'int64'


def test_bo_lam_sach():
    df = pd.DataFrame({
        'ID': [1, 2, 2, 3],
        'Loai': [' A ', 'B', 'B', 'C']
    })

    bo_lam_sach = BoLamSachDuLieu()
    ket_qua, truoc, sau = bo_lam_sach.lam_sach(df)

    assert len(ket_qua) == 3
    assert truoc['so_dong'] == 4
    assert sau['so_dong'] == 3
    assert sau['so_dong_trung'] == 0


if __name__ == "__main__":
    test_gia_tri_thieu()
    test_chuan_hoa_danh_muc()
    test_ban_ghi_trung()
    test_chuan_hoa_kieu()
    test_bo_lam_sach()

    print("Tat ca cac test deu thanh cong!")
