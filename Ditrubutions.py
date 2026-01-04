import numpy as np
import matplotlib.pyplot as plt
import scipy.stats as stats
import seaborn as sns

# --- GENEL AYARLAR ---
sns.set_style("whitegrid")
plt.rcParams.update({'font.size': 12, 'font.family': 'sans-serif'})


def draw_histograms():
    # Yan yana iki grafik alanı oluştur
    fig, ax = plt.subplots(1, 2, figsize=(16, 6))

    # ==========================================
    # 1. DEMAND ANALİZİ (NORMAL DAĞILIM)
    # ==========================================
    # Parametreler (Ortalama 100 ton, Sapma 20 ton)
    mu = 100
    sigma = 20

    # 1000 günlük rastgele veri üret (Simülasyon)
    np.random.seed(42)
    data_demand = np.random.normal(mu, sigma, 1000)

    # Histogramı Çiz
    sns.histplot(data_demand, bins=30, kde=False, stat="density",
                 color="#3498db", edgecolor='black', alpha=0.5, ax=ax[0], label='Historical Data')

    # Üzerine Teorik "Normal Eğrisi"ni Çiz
    x = np.linspace(mu - 4 * sigma, mu + 4 * sigma, 100)
    pdf_normal = stats.norm.pdf(x, mu, sigma)
    ax[0].plot(x, pdf_normal, 'r-', lw=3, label='Normal Fit (Theoretical)')

    # Süslemeler
    ax[0].set_title("Demand Analysis: Goodness-of-Fit\n(Normal Distribution)", fontweight='bold')
    ax[0].set_xlabel("Daily Demand (Tons)")
    ax[0].set_ylabel("Probability Density")
    ax[0].legend()

    # ==========================================
    # 2. LEAD TIME ANALİZİ (GAMMA DAĞILIMI)
    # ==========================================
    # Parametreler (Ortalama ~10 gün ama sağa kuyruklu)
    shape = 2.5  # Şekil parametresi
    scale = 4.0  # Ölçek parametresi

    # Veri Üret
    data_lt = np.random.gamma(shape, scale, 1000)

    # Histogramı Çiz
    sns.histplot(data_lt, bins=30, kde=False, stat="density",
                 color="#e67e22", edgecolor='black', alpha=0.5, ax=ax[1], label='Supplier Logs')

    # Üzerine Teorik "Gamma Eğrisi"ni Çiz
    x_gamma = np.linspace(0, 40, 100)
    pdf_gamma = stats.gamma.pdf(x_gamma, a=shape, scale=scale)
    ax[1].plot(x_gamma, pdf_gamma, color='green', lw=3, label='Gamma Fit (Theoretical)')

    # Süslemeler
    ax[1].set_title("Lead Time Analysis: Goodness-of-Fit\n(Gamma Distribution)", fontweight='bold')
    ax[1].set_xlabel("Lead Time (Days)")
    ax[1].set_ylabel("Probability Density")
    ax[1].legend()

    # ==========================================
    # Kayıt yapılacak
    # ==========================================
    plt.tight_layout()
    filename = "Histogram_Analysis.png"
    plt.savefig(filename, dpi=300)
    print(f"✅ Grafik oluşturuldu: {filename}")


if __name__ == "__main__":
    draw_histograms()