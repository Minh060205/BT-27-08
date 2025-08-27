from flask import Flask, render_template, request, jsonify
from geopy.distance import geodesic
from datetime import datetime

app = Flask(__name__)

# ============================
# Danh sách địa điểm UEH
# ============================
places = {
    "Cơ sở A - 59C Nguyễn Đình Chiểu": (10.779785, 106.699018),
    "Cơ sở B - 279 Nguyễn Tri Phương": (10.762622, 106.660172),
    "Cơ sở C - 91 Đường 3/2": (10.776889, 106.667444),
    "Cơ sở D - 196 Trần Quang Khải": (10.791223, 106.699334),
    "Cơ sở E - 54 Nguyễn Văn Thủ": (10.787115, 106.700832),
    "Cơ sở H - 1A Hoàng Diệu": (10.789321, 106.684532),
    "Cơ sở I - 17 Phạm Ngọc Thạch": (10.779999, 106.695111),
    "Cơ sở N - Nguyễn Văn Linh, Bình Hưng": (10.732410, 106.704519),
    "UEH Hotel – 232/6 Võ Thị Sáu": (10.783857411493143, 106.6852581436102),
    "KTX Trần Hưng Đạo - 135 Trần Hưng Đạo": (10.768212213435849, 106.69503868556842),
    "KTX Nguyễn Chí Thanh - 43-45 Nguyễn Chí Thanh": (10.760603272087025, 106.67192591691064)

}

# ============================
# Voucher
# ============================
voucher_store = {
    "VC10": {"label": "Giảm 10%", "discount": 0.10},
    "VC5":  {"label": "Giảm 5%", "discount": 0.05},
}

# ============================
# Hàm tính giá
# ============================
def base_fare_by_distance(distance_km, table):
    if distance_km < 1: return table["very_near"]
    elif distance_km < 2: return table["near"]
    elif distance_km < 5: return table["medium"]
    elif distance_km < 7: return table["far"]
    else: return table["very_far"]

def calculate_price(distance_km, vehicle, weather, start_time):
    moto_table = {"very_near":10000, "near":15000, "medium":25000, "far":35000, "very_far":50000}
    car4_table = {"very_near":20000, "near":30000, "medium":50000, "far":70000, "very_far":100000}

    if vehicle in ["Xe máy", "Xe máy Plus"]:
        base_fare = base_fare_by_distance(distance_km, moto_table)
        if vehicle == "Xe máy Plus":
            base_fare *= 1.10
    elif vehicle in ["Xe 4 chỗ", "Xe 7 chỗ"]:
        base_fare = base_fare_by_distance(distance_km, car4_table)
        if vehicle == "Xe 7 chỗ":
            base_fare *= 1.35
    else:
        base_fare = 0

    if weather == "Mưa":
        base_fare *= 1.2

    try:
        t = datetime.strptime(start_time, "%H:%M").time()
        if (7 <= t.hour < 9) or (16 <= t.hour < 18):
            base_fare *= 1.3
    except Exception:
        pass

    return round(base_fare, 0)

def apply_voucher(price, code):
    if not code:
        return price
    info = voucher_store.get(code)
    if not info:
        return price
    discount = info["discount"]
    return round(price * (1 - discount), 0)

# ============================
# API Flask
# ============================
@app.route("/")
def index():
    return render_template("index.html", places=list(places.keys()), vouchers=voucher_store)

@app.route("/calculate", methods=["POST"])
def calculate():
    data = request.json
    A = places[data["start"]]
    B = places[data["end"]]
    vehicle = data["vehicle"]
    time_str = data["time"]
    voucher = data.get("voucher", "")
    weather = data.get("weather", "Nắng")  # demo: default = Nắng

    distance_km = geodesic(A, B).km
    price = calculate_price(distance_km, vehicle, weather, time_str)
    final_price = apply_voucher(price, voucher)

    return jsonify({
        "distance": round(distance_km, 2),
        "price": price,
        "final_price": final_price,
        "weather": weather,
        "A": A,
        "B": B
    })

if __name__ == "__main__":
    app.run(debug=True)
