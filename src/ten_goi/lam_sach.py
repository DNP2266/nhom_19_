
import pandas as pd


class GiaTriThieu:
    """Xu ly cac gia tri bi thieu trong du lieu."""

    def xu_ly(self, df):
        df = df.copy()

        for cot in df.columns:
            if df[cot].isnull().any():
                if pd.api.types.is_numeric_dtype(df[cot]):
                    df[cot] = df[cot].fillna(df[cot].median())
                else:
                    gia_tri = df[cot].mode()
                    if not gia_tri.empty:
                        df[cot] = df[cot].fillna(gia_tri[0])

        return df


class ChuanHoaDanhMuc:
    """Chuan hoa cac gia tri thuoc kieu du lieu phan loai."""

    def xu_ly(self, df, cac_cot=None):
        df = df.copy()

        if cac_cot is None:
            cac_cot = df.select_dtypes(include=['object']).columns

        for cot in cac_cot:
            df[cot] = df[cot].apply(
                lambda x: x.replace('\xa0', ' ').strip()
                if isinstance(x, str) else x
            )

        return df


class XuLyBanGhiTrung:
    """Phat hien va xu ly cac ban ghi trung lap."""

    def xu_ly(self, df):
        df = df.copy()
        df = df.drop_duplicates()
        return df


class ChuanHoaKieuDuLieu:
    """Chuan hoa kieu du lieu cua cac cot."""

    def xu_ly(self, df, kieu_du_lieu=None):
        df = df.copy()

        if kieu_du_lieu is not None:
            for cot, kieu in kieu_du_lieu.items():
                df[cot] = df[cot].astype(kieu)

        return df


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
