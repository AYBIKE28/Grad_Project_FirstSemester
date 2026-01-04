import pandas as pd
import numpy as np

# --- 1. SİMÜLASYON AYARLARI ---
SIM_DURATION = 730  # 2 Yıl
Z_SCORE = 1.645  # %95 Hizmet Hedefi

# Lagrange
OPTIMIZED_Q = {
    "LDPE_Film_Clear": 85,
    "PET_Bale_GradeA": 70,
    "PP_Regrind_Mixed": 90,
    "PS_Rigid_Black": 103,
    "PVC_Scrap_Industrial": 107,
    "ABS_Shredded": 100,
    "HDPE_Flakes_White": 97
}

# Veri
df = pd.read_csv('ravago_proje_verileri_24ay.csv')

print(f"--- 24 AYLIK STOKASTİK SİMÜLASYON (DÜZELTİLMİŞ) BAŞLATILIYOR ---\n")

simulation_results = []

for material, group in df.groupby('Hammadde'):
    # Parametreler
    avg_demand_monthly = group['Talep_Miktari_Ton'].mean()
    std_demand_monthly = group['Talep_Miktari_Ton'].std()
    avg_lead_time_days = group['Tedarik_Suresi_Gun'].mean()
    std_lead_time_days = group['Tedarik_Suresi_Gun'].std()

    price = group['Birim_Fiyat_USD'].iloc[0]
    order_cost = group['Siparis_Maliyeti_USD'].iloc[0]
    hold_rate = group['Elde_Tutma_Orani'].iloc[0]

    avg_daily_demand = avg_demand_monthly / 30

    # ROP Hesabı
    L_month = avg_lead_time_days / 30
    sigma_L_month = std_lead_time_days / 30
    combined_variance = (L_month * std_demand_monthly ** 2) + (avg_demand_monthly ** 2 * sigma_L_month ** 2)
    safety_stock = Z_SCORE * np.sqrt(combined_variance)

    # ROP
    reorder_point = (avg_daily_demand * avg_lead_time_days) + safety_stock
    order_qty = OPTIMIZED_Q[material]

    # --- SİMÜLASYON BAŞLANGICI ---
    inventory = reorder_point + order_qty
    pending_orders = []  # Liste: [(varış_günü, miktar)]

    total_ordering_cost = 0
    total_holding_cost = 0
    total_shortage_cost = 0
    stockout_days = 0
    total_demand = 0
    met_demand = 0

    for day in range(1, SIM_DURATION + 1):
        # 1. Sipariş Teslimatı
        new_pending = []
        for arrival, qty in pending_orders:
            if day >= arrival:
                inventory += qty
            else:
                new_pending.append((arrival, qty))
        pending_orders = new_pending

        # 2. Günlük Talep
        daily_demand = np.random.normal(avg_daily_demand, avg_daily_demand * 0.20)
        daily_demand = max(0, daily_demand)
        total_demand += daily_demand

        # 3. Satış
        if inventory >= daily_demand:
            inventory -= daily_demand
            met_demand += daily_demand
        else:
            met_demand += inventory
            shortage = daily_demand - inventory
            inventory = 0
            stockout_days += 1
            # Ceza
            total_shortage_cost += shortage * (price * 0.5)


        # Eldeki Stok + Yoldaki Siparişler
        inventory_position = inventory + sum([o[1] for o in pending_orders])

        # Eğer pozisyon ROP'un altındaysa sipariş ver

        if inventory_position <= reorder_point:
            actual_lead_time = int(np.random.gamma(shape=2, scale=avg_lead_time_days / 2))
            actual_lead_time = max(1, actual_lead_time)

            arrival_day = day + actual_lead_time
            pending_orders.append((arrival_day, order_qty))
            total_ordering_cost += order_cost

        # 5. Maliyet Kaydı
        daily_holding = (inventory * price * hold_rate) / 365
        total_holding_cost += daily_holding

    # --- SONUÇLAR ---
    service_level = (met_demand / total_demand) * 100
    total_cost = total_ordering_cost + total_holding_cost + total_shortage_cost

    simulation_results.append({
        "Hammadde": material,
        "Hizmet Seviyesi (%)": round(service_level, 2),
        "Toplam Maliyet ($)": round(total_cost),
        "Sipariş Maliyeti ($)": round(total_ordering_cost),
        "Stok Tutma Mal. ($)": round(total_holding_cost),
        "Kıtlık (Stockout) Mal. ($)": round(total_shortage_cost)
    })

results_df = pd.DataFrame(simulation_results)
results_df = results_df.sort_values(by="Hizmet Seviyesi (%)")

print(results_df.to_string(index=False))