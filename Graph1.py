import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


sns.set_style("whitegrid")

df = pd.read_csv('ravago_proje_verileri_24ay.csv')

materials = df['Hammadde'].unique()


fig, axes = plt.subplots(nrows=len(materials), ncols=1, figsize=(12, 22), sharex=True)


colors = sns.color_palette("tab10", len(materials))

print(f"Toplam {len(materials)} hammadde için grafikler oluşturuluyor...")

# Her hammadde için döngü
for i, material in enumerate(materials):
    # Sadece o malzemeye ait veriyi çek
    subset = df[df['Hammadde'] == material]

    # Çizim (İlgili subplot eksenine: ax=axes[i])
    sns.lineplot(
        data=subset,
        x="Ay",
        y="Talep_Miktari_Ton",
        ax=axes[i],
        color=colors[i],
        marker='o',
        linewidth=2
    )

    # İngilizce Başlıklar ve Etiketler
    axes[i].set_title(f"{material}", fontsize=12, fontweight='bold', color=colors[i], loc='left')
    axes[i].set_ylabel("Demand (Tons)", fontsize=10)


    axes[i].grid(True, linestyle='--', alpha=0.7)


    if i == len(materials) - 1:
        axes[i].set_xlabel("Time (Month)", fontsize=12)
        axes[i].set_xticks(range(1, 25))  # 1'den 24'e kadar aylar
    else:
        axes[i].set_xlabel("")  # Diğerlerinin altını boş bırak


fig.suptitle("Monthly Demand Fluctuation by Material Type (24-Month Analysis)", fontsize=16, fontweight='bold', y=0.99)


plt.tight_layout()


plt.savefig("Fig1_Vertical_Demand_Analysis.png", dpi=300, bbox_inches='tight')
plt.show()

print("Grafik 'Fig1_Vertical_Demand_Analysis.png' olarak kaydedildi.")

