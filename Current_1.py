import pandas as pd
import numpy as np

# --- PARAMETRELER (Kısıtsız/Mevcut Durum) ---
# Q: Mevcut Sipariş Miktarı (Klasik EOQ)
# SS: Mevcut Güvenlik Stoğu (Yaklaşık değerler - Hesapla.py'den gelenler)

MATERIALS = {
    "LDPE_Film_Clear": {"Q": 249, "SS": 280, "v": 3.40},
    "PET_Bale_GradeA": {"Q": 154, "SS": 276, "v": 2.85},
    "PP_Regrind_Mixed": {"Q": 176, "SS": 251, "v": 1.60},
    "PS_Rigid_Black": {"Q": 189, "SS": 362, "v": 1.40},
    "PVC_Scrap_Industrial": {"Q": 165, "SS": 266, "v": 1.05},
    "ABS_Shredded": {"Q": 143, "SS": 346, "v": 1.25},
    "HDPE_Flakes_White": {"Q": 140, "SS": 272, "v": 1.15}
}

WAREHOUSE_CAPACITY = 4800
SIM_DURATION = 365

print("--- MEVCUT DURUM ANALİZİ (DÜZELTİLMİŞ) ---")
print(f"Depo Kapasitesi: {WAREHOUSE_CAPACITY} m3\n")

daily_volumes = []
np.random.seed(42)

overflow_days = 0
max_vol = 0

for day in range(SIM_DURATION):
    current_day_vol = 0

    for name, params in MATERIALS.items():
        # Mantık: Depodaki mal = Güvenlik Stoğu + (O anki Döngü Stoğu)

        if np.random.random() < 0.15:
            cycle_stock = params["Q"]
        else:
            # Diğer günler Q ile 0 arasında rastgele bir yerdedir
            cycle_stock = params["Q"] * np.random.uniform(0.1, 0.9)

        # Toplam Stok = Güvenlik Stoğu + Döngü Stoğu
        total_stock_ton = params["SS"] + cycle_stock

        # Hacim Hesabı
        vol = total_stock_ton * params["v"]
        current_day_vol += vol

    daily_volumes.append(current_day_vol)

    if current_day_vol > max_vol: max_vol = current_day_vol
    if current_day_vol > WAREHOUSE_CAPACITY: overflow_days += 1

print(f"Maksimum Ulaşılan Hacim: {round(max_vol, 2)} m3")
print(f"Kapasite Aşımı (Overflow): {round(max_vol - WAREHOUSE_CAPACITY, 2)} m3")
print(f"Kapasite Aşılan Gün Sayısı: {overflow_days} gün ({round(overflow_days / SIM_DURATION * 100, 1)}%)")

# Veri kaydı ypılcak
df_vol = pd.DataFrame(daily_volumes, columns=["Used_Volume"])
try:
    df_vol.to_excel("current_state_volume.xlsx", index=False)
    print("\nVeri 'current_state_volume.xlsx' olarak kaydedildi.")
except:
    # Eğer openpyxl yüklenemezse CSV olarak kaydet, işimiz görülsün
    df_vol.to_csv("current_state_volume.csv", index=False)
    print("\n(Excel hatası nedeniyle .csv olarak kaydedildi)")