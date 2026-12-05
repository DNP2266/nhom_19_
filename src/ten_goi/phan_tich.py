import pandas as pd
import numpy as np

class ThongKeCoBan:
    """Thực hiện các phép thống kê cơ bản trên dữ liệu."""

    def thong_ke_mo_ta(self, df, cac_cot=None):
        """Thống kê mô tả các cột số."""
        if cac_cot is None:
            cac_cot = df.select_dtypes(include='number').columns

        return df[cac_cot].describe()

    def dem_gia_tri(self, df, cot):
        """Đếm số lần xuất hiện của từng giá trị."""
        return df[cot].value_counts()

    def tinh_trung_binh(self, df, cot):
        """Tính giá trị trung bình."""
        return df[cot].mean()

    def tinh_trung_vi(self, df, cot):
        """Tính trung vị."""
        return df[cot].median()

    def tinh_do_lech_chuan(self, df, cot):
        """Tính độ lệch chuẩn."""
        return df[cot].std()

    def thong_ke_nhom(self, df, cot_nhom, cot_tinh_toan):
        """Thống kê dữ liệu theo từng nhóm."""
        return df.groupby(cot_nhom)[cot_tinh_toan].agg(
            ['count', 'mean', 'median', 'min', 'max']
        )


class PhanTichTaiNan:
    def phan_bo_muc_do(self, df):
        pass

    def phan_tich_theo_tuoi_xe(self, df):
        pass

    def phan_tich_theo_loai_duong(self, df):
        pass

    def phan_tich_theo_khu_vuc(self, df):
        pass

    def phan_tich_theo_nam(self, df):
        pass


class PhanTichKetHop:
    def phan_tich_cheo(self, df, cot_1, cot_2):
        pass

    def phan_tich_tuoi_xe_loai_duong(self, df):
        pass

    def tim_nhom_cao_nhat(self, df):
        pass

    def so_sanh_ty_le(self, df, cot_nhom):
        pass


def tong_hop(du_lieu, cot_nhom):
    """Tổng hợp số vụ tai nạn và tỷ lệ theo nhóm."""
    pass







class PhanTichTheoNhomTuoi:
    """Phân tích tai nạn theo nhóm tuổi phương tiện."""

    def tao_nhom_tuoi(self, df):
        """Phân chia tuổi xe thành các nhóm."""

        df = df.copy()

        tuoi = pd.to_numeric(
            df['Age_of_Vehicle'], errors='coerce'
        )

        df['Nhom_Tuoi_Xe'] = pd.cut(
            tuoi.where(tuoi >= 0),
            bins=[0, 3, 5, 10, 15, 20, 30, float('inf')],
            labels=[
                '0-3', '4-5', '6-10', '11-15',
                '16-20', '21-30', 'Tren 30'
            ],
            include_lowest=True
        )

        df['Nhom_Tuoi_Xe'] = (
            df['Nhom_Tuoi_Xe'].cat.add_categories(['Khong ro'])
            .fillna('Khong ro')
        )

        return df

    def phan_tich(self, df):
        """Phân tích mức độ nghiêm trọng theo nhóm tuổi xe."""

        df = self.tao_nhom_tuoi(df)

        return tong_hop(df, 'Nhom_Tuoi_Xe')

    def theo_loai_duong(self, df):
        """Phân tích nhóm tuổi xe kết hợp loại đường."""

        df = self.tao_nhom_tuoi(df)

        return tong_hop(
            df,
            ['Nhom_Tuoi_Xe', 'Road_Type']
        )


class PhanTichTheoLoaiDuong:
    """Phân tích tai nạn theo loại đường."""

    def theo_loai_duong(self, df):
        """Thống kê tai nạn theo loại đường."""

        return tong_hop(df, 'Road_Type')

    def theo_khu_vuc(self, df):
        """So sánh tai nạn giữa thành thị và nông thôn."""

        return tong_hop(df, 'Urban_or_Rural_Area')


class PhanTichTyLeNghiemTrong:
    """Phân tích tỷ lệ tai nạn nghiêm trọng."""

    def theo_nhom(self, df, cot_nhom):
        """Tính tỷ lệ tai nạn nghiêm trọng theo nhóm."""

        return tong_hop(df, cot_nhom)

    def ty_le_cao_nhat(self, df, cot_nhom, cot_ty_le='ty_le_tu_vong'):
        """Tìm nhóm có tỷ lệ cao nhất."""

        ket_qua = tong_hop(df, cot_nhom)

        return ket_qua.loc[
            ket_qua[cot_ty_le].idxmax()
        ]

class PhanTichTheoThoiGian:
    """Phân tích sự thay đổi tai nạn theo thời gian."""

    def theo_ngay_trong_tuan(self, df):
        """Phân tích theo ngày trong tuần."""

        return tong_hop(df, 'Day_of_Week')

    def theo_nam(self, df):
        """Phân tích theo năm."""

        df = df.copy()

        df['Year'] = pd.to_datetime(
            df['Date'], errors='coerce'
        ).dt.year

        df = df[df['Year'].between(2005, 2017)]

        return tong_hop(df, 'Year')

    def theo_thoi_diem(self, df):
        """Phân tích theo thời điểm trong ngày."""

        df = df.copy()

        gio = pd.to_datetime(
            df['Time'], format='%H:%M', errors='coerce'
        ).dt.hour

        df['Thoi_Diem'] = pd.cut(
            gio,
            bins=[-1, 5, 11, 17, 23],
            labels=[
                'Dem (00-05)',
                'Sang (06-11)',
                'Chieu (12-17)',
                'Toi (18-23)'
            ]
        )

        return tong_hop(df, 'Thoi_Diem')


class PhanTichMoiTruong:
    """Phân tích tai nạn theo điều kiện môi trường."""

    def theo_mat_duong(self, df):
        """Phân tích theo điều kiện mặt đường."""

        return tong_hop(df, 'Road_Surface_Conditions')

    def theo_thoi_tiet(self, df):
        """Phân tích theo điều kiện thời tiết."""

        return tong_hop(df, 'Weather_Conditions')

    def ket_hop(self, df):
        """Phân tích kết hợp mặt đường và thời tiết."""

        return tong_hop(
            df,
            ['Road_Surface_Conditions', 'Weather_Conditions']
        )

class PhanTichTheoLoaiXe:
    """Phân tích tai nạn theo loại phương tiện."""

    def phan_tich(self, df):
        """Thống kê tai nạn theo loại phương tiện."""

        df = df.dropna(subset=['Vehicle_Type'])

        return tong_hop(
            df,
            'Vehicle_Type'
        )

    def dem_tan_suat(self, df):
        """Đếm số phương tiện thuộc từng loại."""

        return df['Vehicle_Type'].value_counts()

    def theo_nhom_tuoi(self, df):
        """Phân tích loại xe kết hợp nhóm tuổi xe."""

        df = df.copy()

        df = PhanTichTheoNhomTuoi().tao_nhom_tuoi(df)

        return tong_hop(
            df,
            ['Vehicle_Type', 'Nhom_Tuoi_Xe']
        )

class BoPhanTichTaiNan:
    """Điều phối các phép tổng hợp và trả lời câu hỏi phân tích."""

    def __init__(self, du_lieu_tai_nan, du_lieu_phuong_tien):

        self.du_lieu_tai_nan = du_lieu_tai_nan.copy()
        self.du_lieu_phuong_tien = du_lieu_phuong_tien.copy()

        self.thong_ke = ThongKeCoBan()
        self.theo_tuoi = PhanTichTheoNhomTuoi()
        self.theo_duong = PhanTichTheoLoaiDuong()
        self.theo_loai_xe = PhanTichTheoLoaiXe()
        self.ty_le = PhanTichTyLeNghiemTrong()
        self.theo_thoi_gian = PhanTichTheoThoiGian()
        self.moi_truong = PhanTichMoiTruong()

        # Ghép thông tin tai nạn vào từng phương tiện.
        self.du_lieu_ket_hop = self.du_lieu_phuong_tien.merge(
            self.du_lieu_tai_nan[
                [
                    'Accident_Index',
                    'Accident_Severity',
                    'Road_Type',
                    'Urban_or_Rural_Area'
                ]
            ],
            on='Accident_Index',
            how='left',
            validate='many_to_one'
        )

def tra_loi_cau_hoi(bo_phan):
    """Tổng hợp các kết quả trực tiếp trả lời câu hỏi đề tài."""

    tn = bo_phan.du_lieu_tai_nan
    pt = bo_phan.du_lieu_ket_hop

    ket_qua = {
        # 1. Mức độ nghiêm trọng
        'theo_ngay_trong_tuan':
            bo_phan.theo_thoi_gian.theo_ngay_trong_tuan(tn),

        'theo_nam':
            bo_phan.theo_thoi_gian.theo_nam(tn),

        'theo_loai_duong':
            bo_phan.theo_duong.theo_loai_duong(tn),

        'theo_khu_vuc':
            bo_phan.theo_duong.theo_khu_vuc(tn),

        'theo_thoi_diem':
            bo_phan.theo_thoi_gian.theo_thoi_diem(tn),

        # 2. Đặc điểm phương tiện
        'theo_loai_xe':
            bo_phan.theo_loai_xe.phan_tich(pt),

        'theo_nhom_tuoi':
            bo_phan.theo_tuoi.phan_tich(pt),

        'tuoi_xe_va_loai_xe':
            bo_phan.theo_loai_xe.theo_nhom_tuoi(pt),

        # 3. Yếu tố môi trường
        'theo_mat_duong':
            bo_phan.moi_truong.theo_mat_duong(tn),

        'theo_thoi_tiet':
            bo_phan.moi_truong.theo_thoi_tiet(tn),

        # 4. Phân tích kết hợp
        'tuoi_xe_va_loai_duong':
            bo_phan.theo_tuoi.theo_loai_duong(pt)
    }

    return ket_qua