"""Đọc sao kê (CSV) và sổ chi tiết (Excel) về CÙNG một dạng:
ngày, số tiền có dấu (+ tiền vào, - tiền ra), diễn giải."""
import pandas as pd


def tien(cot):
    # "15.860.000" -> 15860000 ; ô trống "" -> 0
    so = cot.str.replace(".", "", regex=False).replace("", "0")
    return pd.to_numeric(so, errors="raise").astype("int64")


def doc_sao_ke(duong_dan="sao_ke_ngan_hang.csv"):
    df = pd.read_csv(duong_dan, dtype=str, keep_default_na=False)
    return pd.DataFrame({
        "ngay": pd.to_datetime(df["Ngày GD"], format="%d/%m/%Y"),
        "so_tien": tien(df["Ghi có"]) - tien(df["Ghi nợ"]),  # có = vào
        "dien_giai": df["Diễn giải"],
        "ma": df["Số tham chiếu"],
        "so_du": tien(df["Số dư"]),
    })


def doc_so_chi_tiet(duong_dan="so_chi_tiet_112.xlsx"):
    df = pd.read_excel(duong_dan)
    return pd.DataFrame({
        "ngay": pd.to_datetime(df["Ngày CT"]),
        "so_tien": (df["Nợ"] - df["Có"]).astype("int64"),   # Nợ 112 = vào
        "dien_giai": df["Diễn giải"],
        "ma": df["Số CT"],
        "so_du": df["Số dư"].astype("int64"),
    })


def vn(x):
    return f"{int(x):,}".replace(",", ".")


if __name__ == "__main__":
    DAU_KY = 245_300_000
    for ten, df in [("Sao kê", doc_sao_ke()), ("Sổ chi tiết", doc_so_chi_tiet())]:
        vao = df.loc[df.so_tien > 0, "so_tien"].sum()
        ra = -df.loc[df.so_tien < 0, "so_tien"].sum()
        tinh = DAU_KY + vao - ra
        cuoi = df["so_du"].iloc[-1]
        print(f"{ten}: {len(df)} dòng, vào {vn(vao)}, ra {vn(ra)}")
        ket = "khớp" if tinh == cuoi else "LỆCH"
        print(f"  đầu kỳ + vào - ra = {vn(tinh)} | cột số dư {vn(cuoi)}: {ket}")
    lech = doc_sao_ke()["so_du"].iloc[-1] - doc_so_chi_tiet()["so_du"].iloc[-1]
    print(f"Số dư ngân hàng hơn số dư sổ: {vn(lech)} đồng")
