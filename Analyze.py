import pandas as pd
import numpy as np

# 1. Oluşturduğun veriyi oku
df = pd.read_csv('ravago_proje_verileri_24ay.csv')

# 2. Sabit Parametreler (Görselden aldığımız)
# Not: Z değeri %95 Hizmet Seviyesi (Service Level) için 1.645 alınır.
Z_score = 1.645

print("--- HAMMADDE BAZLI İSTATİSTİKSEL ANALİZ VE EOQ HESABI ---\n")

results = []

# Her hammadde grubu için döngü
for material, group in df.groupby('Hammadde'):
    # A. İstatistiksel Verileri Çek
    avg_demand_monthly = group['Talep_Miktari_Ton'].mean()
    std_demand_monthly = group['Talep_Miktari_Ton'].std()

    avg_lead_time_days = group['Tedarik_Suresi_Gun'].mean()
    std_lead_time_days = group['Tedarik_Suresi_Gun'].std()

    avg_price = group['Birim_Fiyat_USD'].mean()

    # Görseldeki tablodan sabitleri alalım (İlk satırdan okuyoruz)
    ordering_cost = group['Siparis_Maliyeti_USD'].iloc[0]
    holding_rate = group['Elde_Tutma_Orani'].iloc[0]
    unit_volume = group['Birim_Hacim_m3'].iloc[0]

    # B. Yıllık Değerlere Dönüştürme
    D_annual = avg_demand_monthly * 12  # Yıllık Talep
    H_holding_cost = avg_price * holding_rate  # Yıllık Elde Tutma Maliyeti (Birim başına)

    # C. EOQ Hesaplama (Klasik Formül)
    # EOQ = karekök( (2 * D * S) / H )
    eoq = np.sqrt((2 * D_annual * ordering_cost) / H_holding_cost)

    # D. Güvenlik Stoğu (Safety Stock) Hesaplama - Rapordaki Karmaşık Formül
    # Formül: SS = Z * karekök( (L_avg * sigma_D^2) + (D_avg_daily^2 * sigma_LT^2) )
    # Dikkat: Formülde zaman birimleri uyumlu olmalı. Biz ayı baz alıyoruz.
    # Ayı güne çevirirken 30 gün varsayımı yapalım.

    L_avg_month = avg_lead_time_days / 30
    sigma_L_month = std_lead_time_days / 30

    # Varyansların birleşimi (Karelerin toplamı)
    # 1. Talep belirsizliğinden gelen risk (Tedarik süresi boyunca talep oynarsa)
    risk_demand = L_avg_month * (std_demand_monthly ** 2)

    # 2. Tedarik süresi belirsizliğinden gelen risk (Süre uzarsa ortalama talep kadar açık oluşur)
    risk_lead_time = (avg_demand_monthly ** 2) * (sigma_L_month ** 2)

    combined_std_dev = np.sqrt(risk_demand + risk_lead_time)

    safety_stock = Z_score * combined_std_dev

    # E. Reorder Point (R)
    # R = (Tedarik Süresindeki Ortalama Talep) + Güvenlik Stoğu
    demand_during_lead_time = avg_demand_monthly * L_avg_month
    reorder_point = demand_during_lead_time + safety_stock

    # F. Depo Hacim Kontrolü (Lagrange için Hazırlık)

    max_inventory_volume = (eoq + safety_stock) * unit_volume

    results.append({
        "Hammadde": material,
        "Yıllık Talep (D)": round(D_annual),
        "Ort. Fiyat ($)": round(avg_price, 2),
        "EOQ (Miktar)": round(eoq),
        "Güvenlik Stoğu (Ton)": round(safety_stock),
        "Yeniden Sipariş Noktası (ROP)": round(reorder_point),
        "Gereken Depo Hacmi (m3)": round(max_inventory_volume)
    })


results_df = pd.DataFrame(results)

#  (Hacme göre sıralma yapılacak)
results_df = results_df.sort_values(by="Gereken Depo Hacmi (m3)", ascending=False)


try:
    print(results_df.to_markdown(index=False))
except:
    print(results_df)


results_df.to_csv('eoq_sonuclari.csv', index=False)