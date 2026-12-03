from abc import ABC, abstractmethod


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