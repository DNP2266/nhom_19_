
from pathlib import Path
import matplotlib.pyplot as plt


class BieuDo:
    """Tao va luu cac bieu do phuc vu phan tich du lieu."""

    def __init__(self, thu_muc_luu="reports/figures"):
        self.thu_muc_luu = Path(thu_muc_luu)
        self.thu_muc_luu.mkdir(parents=True, exist_ok=True)

    def ve_bieu_do_cot(self, du_lieu, tieu_de, truc_x, truc_y, ten_file):
        """Ve bieu do cot."""
        fig, ax = plt.subplots()

        ax.bar(du_lieu[truc_x], du_lieu[truc_y])

        ax.set_title(tieu_de)
        ax.set_xlabel(truc_x)
        ax.set_ylabel(truc_y)

        plt.xticks(rotation=45)
        fig.tight_layout()

        self.luu_bieu_do(fig, ten_file)

    def ve_bieu_do_duong(self, du_lieu, tieu_de, truc_x, truc_y, ten_file):
        """Ve bieu do duong."""
        fig, ax = plt.subplots()

        ax.plot(du_lieu[truc_x], du_lieu[truc_y], marker='o')

        ax.set_title(tieu_de)
        ax.set_xlabel(truc_x)
        ax.set_ylabel(truc_y)

        plt.xticks(rotation=45)
        fig.tight_layout()

        self.luu_bieu_do(fig, ten_file)

    def ve_bieu_do_tron(self, du_lieu, tieu_de, ten_file):
        """Ve bieu do tron."""
        fig, ax = plt.subplots()

        ax.pie(
            du_lieu.values,
            labels=du_lieu.index,
            autopct='%1.1f%%'
        )

        ax.set_title(tieu_de)

        self.luu_bieu_do(fig, ten_file)

    def ve_histogram(self, du_lieu, tieu_de, truc_x, ten_file):
        """Ve bieu do phan phoi."""
        fig, ax = plt.subplots()

        ax.hist(du_lieu, bins=20, edgecolor='black')

        ax.set_title(tieu_de)
        ax.set_xlabel(truc_x)
        ax.set_ylabel("Tan suat")

        self.luu_bieu_do(fig, ten_file)

    def ve_boxplot(self, du_lieu, tieu_de, truc_x, truc_y, ten_file):
        """Ve bieu do hop."""
        fig, ax = plt.subplots()

        nhom = du_lieu.groupby(truc_x)[truc_y].apply(list)

        ax.boxplot(
            nhom.values,
            tick_labels=nhom.index
        )

        ax.set_title(tieu_de)
        ax.set_xlabel(truc_x)
        ax.set_ylabel(truc_y)

        plt.xticks(rotation=45)
        fig.tight_layout()

        self.luu_bieu_do(fig, ten_file)

    def ve_heatmap(self, du_lieu, tieu_de, ten_file):
        """Ve heatmap."""
        fig, ax = plt.subplots()

        anh = ax.imshow(du_lieu, cmap='YlOrRd', aspect='auto')

        ax.set_title(tieu_de)
        fig.colorbar(anh, ax=ax)

        if hasattr(du_lieu, 'columns'):
            ax.set_xticks(range(len(du_lieu.columns)))
            ax.set_xticklabels(du_lieu.columns, rotation=45)

            ax.set_yticks(range(len(du_lieu.index)))
            ax.set_yticklabels(du_lieu.index)

        fig.tight_layout()

        self.luu_bieu_do(fig, ten_file)

    def luu_bieu_do(self, fig, ten_file):
        """Luu bieu do vao thu muc quy dinh."""
        duong_dan = self.thu_muc_luu / ten_file
        duong_dan.parent.mkdir(parents=True, exist_ok=True)

        fig.savefig(duong_dan, bbox_inches='tight')
        plt.close(fig)

        return duong_dan
