def doc_csv(duong_dan):
    with open(duong_dan, "r", encoding="utf-8") as f:
        dong = f.readlines()

    cot = dong[0].strip().split(",")

    # Loại bỏ dấu ngoặc kép ở tên cột
    cot = [c.strip('"') for c in cot]

    du_lieu = []

    for d in dong[1:]:
        gia_tri = d.strip().split(",")

        # Loại bỏ dấu ngoặc kép ở giá trị
        gia_tri = [g.strip('"') for g in gia_tri]

        ban_ghi = {}

        for i in range(len(cot)):
            ban_ghi[cot[i]] = gia_tri[i]

        du_lieu.append(ban_ghi)

    return du_lieu