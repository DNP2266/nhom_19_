from src.ten_goi.nap import doc_csv

def dem_missing(du_lieu):
    ket_qua = {}

    if not du_lieu:
        return ket_qua

    # Khởi tạo tất cả cột với số missing = 0
    for cot in du_lieu[0]:
        ket_qua[cot] = 0

    # Đếm missing
    for dong in du_lieu:
        for cot, gia_tri in dong.items():
            if gia_tri == "NA" or gia_tri == "":
                ket_qua[cot] += 1

    return ket_qua
du_lieu = doc_csv("data/raw/Accident_Information.csv")


x = dem_missing(du_lieu)

for i in x:
    print(i, x[i], sep='\t')
