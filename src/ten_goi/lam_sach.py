
import pandas as pd


# =============================== GiaTriThieu =====================================
class GiaTriThieu:
    """Chuan hoa cac cach bieu dien gia tri thieu."""

    def xu_ly(self, df):
        df = df.copy()

        cac_gia_tri_thieu = [
            '', 'NA', 'N/A', 'NaN',
            'NULL', 'None'
        ]
        df = df.replace(cac_gia_tri_thieu, pd.NA)

        for cot in df.select_dtypes(include=['number']).columns:
            df[cot] = df[cot].replace(
                [float('inf'), float('-inf')],
                pd.NA
            )

        return df


# CACH SU DUNG TRONG FILE KHAC:
# from src.ten_goi.lam_sach import GiaTriThieu
#
# xu_ly = GiaTriThieu()
# df = xu_ly.xu_ly(df)
#
# Chuc nang:
# - Chuan hoa cac gia tri vo cuc trong cot so thanh NA.
# - Tra ve DataFrame moi, khong thay doi DataFrame ban dau.


# =============================== ChuanHoaDanhMuc =====================================
class ChuanHoaDanhMuc:
    """Chuan hoa cac gia tri danh muc va xu ly gia tri khong hop le."""

    def xu_ly(self, df, gia_tri_loi=None):
        df = df.copy()

        if gia_tri_loi is not None:
            for cot, gia_tri in gia_tri_loi.items():
                if cot in df.columns:
                    df[cot] = df[cot].replace(gia_tri, pd.NA)

        # Chuan hoa khoang trang va NBSP
        for cot in df.select_dtypes(include=['object', 'string']).columns:
            df[cot] = df[cot].apply(
                lambda x: x.replace('\xa0', ' ').strip()
                if isinstance(x, str) else x
            )

        return df


# CACH SU DUNG TRONG FILE KHAC:
# from src.ten_goi.lam_sach import ChuanHoaDanhMuc
#
# Khai bao cac gia tri khong hop le:
# gia_tri_loi = {
#     'Road_Type': ['Unknown', 'Data missing or out of range'],
#     'Sex_of_Driver': ['Not known', 'Data missing or out of range']
# }
#
# xu_ly = ChuanHoaDanhMuc()
# df = xu_ly.xu_ly(df, gia_tri_loi)
#
# Chuc nang:
# - Chuyen cac gia tri danh muc khong hop le thanh NA.
# - Loai bo khoang trang thua o dau va cuoi chuoi.
# - Chuan hoa ky tu NBSP.


# =============================== XuLyBanGhiTrung =====================================
class XuLyBanGhiTrung:
    """Phat hien va xu ly cac ban ghi trung lap."""

    def xu_ly(self, df):
        df = df.copy()
        df = df.drop_duplicates()
        return df


# CACH SU DUNG TRONG FILE KHAC:
# from src.ten_goi.lam_sach import XuLyBanGhiTrung
#
# xu_ly = XuLyBanGhiTrung()
# df = xu_ly.xu_ly(df)
#
# Chuc nang:
# - Xoa cac dong trung lap.
# - Giu lai ban ghi xuat hien dau tien.


# =============================== ChuanHoaKieuDuLieu =====================================
class ChuanHoaKieuDuLieu:
    """Chuan hoa kieu du lieu cua cac cot."""

    def xu_ly(self, df, kieu_du_lieu=None):
        df = df.copy()

        if kieu_du_lieu is not None:
            for cot, kieu in kieu_du_lieu.items():
                df[cot] = df[cot].astype(kieu)

        return df


# CACH SU DUNG TRONG FILE KHAC:
# from src.ten_goi.lam_sach import ChuanHoaKieuDuLieu
#
# Khai bao kieu du lieu can chuyen:
# kieu_du_lieu = {
#     'Accident_Index': 'string',
#     'Number_of_Vehicles': 'int64',
#     'Longitude': 'float64'
# }
#
# xu_ly = ChuanHoaKieuDuLieu()
# df = xu_ly.xu_ly(df, kieu_du_lieu)
#
# Chuc nang:
# - Chuyen kieu du lieu cua cac cot theo yeu cau.
# - Chi xu ly cac cot duoc khai bao trong dictionary.


# =============================== KetQuaThongKeLamSach =====================================
class KetQuaThongKeLamSach:
    """Luu cac chi so sau khi lam sach du lieu."""

    def thong_ke(self, df):
        return {
            'so_dong': len(df),
            'so_cot': len(df.columns),
            'so_gia_tri_thieu': int(df.isnull().sum().sum()),
            'so_dong_trung': int(df.duplicated().sum()),
            'kieu_du_lieu': df.dtypes.astype(str).to_dict()
        }


# CACH SU DUNG TRONG FILE KHAC:
# from src.ten_goi.lam_sach import KetQuaThongKeLamSach
#
# thong_ke = KetQuaThongKeLamSach()
# ket_qua = thong_ke.thong_ke(df)
# print(ket_qua)
#
# Chuc nang:
# - Thong ke so dong va so cot.
# - Dem tong so gia tri thieu.
# - Dem so dong trung lap.
# - Hien thi kieu du lieu cua tung cot.


# =============================== BoLamSachDuLieu =====================================
class BoLamSachDuLieu:
    """Dieu phoi toan bo pipeline lam sach du lieu."""

    def __init__(self):
        self.gia_tri_thieu = GiaTriThieu()
        self.chuan_hoa_danh_muc = ChuanHoaDanhMuc()
        self.ban_ghi_trung = XuLyBanGhiTrung()
        self.chuan_hoa_kieu = ChuanHoaKieuDuLieu()
        self.thong_ke = KetQuaThongKeLamSach()

    def lam_sach(self, df, kieu_du_lieu=None, cac_cot=None):
        # Thong ke truoc khi lam sach
        truoc = self.thong_ke.thong_ke(df)

        # Pipeline lam sach
        df = self.chuan_hoa_danh_muc.xu_ly(df, cac_cot)
        df = self.gia_tri_thieu.xu_ly(df)
        df = self.ban_ghi_trung.xu_ly(df)
        df = self.chuan_hoa_kieu.xu_ly(df, kieu_du_lieu)

        # Thong ke sau khi lam sach
        sau = self.thong_ke.thong_ke(df)

        return df, truoc, sau


# CACH SU DUNG TRONG FILE KHAC:
#
# 1. Import class:
# from src.ten_goi.lam_sach import BoLamSachDuLieu
#
# 2. Khai bao cac gia tri danh muc khong hop le:
# gia_tri_loi = {
#     'Road_Type': ['Unknown', 'Data missing or out of range'],
#     'Sex_of_Driver': ['Not known', 'Data missing or out of range']
# }
#
# 3. Khai bao kieu du lieu:
# kieu_du_lieu = {
#     'Number_of_Vehicles': 'int64',
#     'Longitude': 'float64'
# }
#
# 4. Khoi tao va chay pipeline:
# bo_lam_sach = BoLamSachDuLieu()
#
# df_sach, truoc, sau = bo_lam_sach.lam_sach(
#     df,
#     kieu_du_lieu=kieu_du_lieu,
#     cac_cot=gia_tri_loi
# )
#
# 5. Xem ket qua:
# print(df_sach.head())
# print('Truoc khi lam sach:', truoc)
# print('Sau khi lam sach:', sau)
#
# Chuc nang:
# - Dieu phoi cac class lam sach theo pipeline.
# - Thong ke du lieu truoc va sau khi lam sach.
# - Tra ve DataFrame da lam sach va hai bang thong ke.
