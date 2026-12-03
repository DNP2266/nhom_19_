"""Cac lop co so, giao dien va ngoai le dung chung cho goi du lieu."""

from abc import ABC, abstractmethod


class LoiDuAnError(Exception):
    """Ngoai le co so cho cac loi nghiep vu cua du an."""


class TepKhongTonTaiError(LoiDuAnError):
    """Duong dan hoac tep du lieu khong ton tai."""


class DuLieuRongError(LoiDuAnError):
    """Bang du lieu khong co ban ghi hoac khong co du lieu de xu ly."""


class LoiNapDuLieuError(LoiDuAnError):
    """Khong the nap du lieu tu nguon hoac dinh dang khong ho tro."""


class ThieuCotError(LoiDuAnError):
    """Bang du lieu thieu mot hoac nhieu cot bat buoc."""


class GiaTriThieuToanBoError(LoiDuAnError):
    """Mot cot bat buoc chi chua gia tri thieu."""


class LoiLamSachError(LoiDuAnError):
    """Co loi khi lam sach hoac chuan hoa du lieu."""


class LoiPhanTichError(LoiDuAnError):
    """Tham so hoac du lieu khong hop le trong giai doan phan tich."""


class BoNapDuLieu(ABC):
    """Giao dien co so cho cac lop doc mot dinh dang du lieu."""

    @abstractmethod
    def doc(self):
        """Doc du lieu va tra ve DataFrame."""
        pass


class BuocLamSach(ABC):
    """Giao dien co so cho tung buoc trong pipeline lam sach."""

    @property
    @abstractmethod
    def ten_buoc(self):
        """Tra ve ten dinh danh cua buoc lam sach."""
        pass

    @abstractmethod
    def ap_dung(self, du_lieu):
        """Ap dung buoc lam sach va tra ve du lieu da xu ly."""
        pass


class XuLyDuLieu(ABC):
    """Lớp cơ sở cho các thao tác xử lý dữ liệu."""

    @abstractmethod
    def thuc_hien(self):
        """Thực hiện thao tác xử lý dữ liệu."""
        pass


class DocDuLieu(XuLyDuLieu):
    """Lớp cơ sở cho các thao tác đọc dữ liệu."""

    @abstractmethod
    def doc(self, duong_dan):
        """Đọc dữ liệu từ nguồn."""
        pass


class LamSachDuLieu(XuLyDuLieu):
    """Lớp cơ sở cho các thao tác làm sạch dữ liệu."""

    @abstractmethod
    def lam_sach(self, du_lieu):
        """Làm sạch dữ liệu đầu vào."""
        pass


class PhanTichDuLieu(XuLyDuLieu):
    """Lớp cơ sở cho các thao tác phân tích dữ liệu."""

    @abstractmethod
    def phan_tich(self, du_lieu):
        """Phân tích dữ liệu đầu vào."""
        pass