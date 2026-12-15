import pandas as pd
import numpy as np
from scipy.signal import butter, filtfilt, welch, detrend

print("Advanced EEG Processing Started...")

# =========================
# FILE PATHS
# =========================
input_file = "manojsir_con.csv"
output_file = "advanced_male_dataset.csv"

# =========================
# SETTINGS
# =========================
window_size = 256
subject_id = 1
gender = "male"

# =========================
# LOAD DATA
# =========================
df = pd.read_csv(input_file)
df = df.dropna().reset_index(drop=True)

channel_cols = [col for col in df.columns if "Channel" in col]

# =========================
# SAMPLING RATE
# =========================
time_diff = np.mean(np.diff(df["Timestamp"].values))
fs = int(round(1 / time_diff))

print("Sampling Frequency:", fs)

# =========================
# BAND DEFINITIONS
# =========================
bands = {
    "Alpha": (8, 12),
    "Beta": (13, 30),
    "Gamma": (30, 45)
}

# =========================
# FILTER
# =========================
def bandpass(signal, low, high, fs):
    nyq = 0.5 * fs
    low /= nyq
    high /= nyq
    b, a = butter(4, [low, high], btype='band')
    return filtfilt(b, a, signal)

# =========================
# ARTIFACT REMOVAL
# =========================
def remove_artifacts(signal):
    # remove extreme spikes (eye blink approx)
    z = (signal - np.mean(signal)) / np.std(signal)
    signal[np.abs(z) > 3] = np.mean(signal)
    return signal

# =========================
# NORMALIZATION
# =========================
def normalize(signal):
    return (signal - np.mean(signal)) / (np.std(signal) + 1e-8)

# =========================
# PSD
# =========================
def compute_psd(signal, fs, band):
    f, p = welch(signal, fs=fs)
    idx = (f >= band[0]) & (f <= band[1])
    return np.trapz(p[idx], f[idx])

# =========================
# DE
# =========================
def compute_de(signal):
    var = np.var(signal)
    return 0.5 * np.log(2 * np.pi * np.e * var + 1e-8)

# =========================
# LDS (smoothed log energy)
# =========================
def compute_lds(signal):
    energy = np.mean(signal**2)
    return np.log(energy + 1e-8)

# =========================
# PROCESSING
# =========================
rows = []
half = window_size // 2

# padding for full length output
padded = {}
for ch in channel_cols:
    padded[ch] = np.pad(df[ch].values, (half, half), mode='reflect')

for i in range(len(df)):

    features = {}

    for band_name, band_range in bands.items():
        psd_vals = []
        de_vals = []
        lds_vals = []

        for ch in channel_cols:
            signal = padded[ch][i:i+window_size]

            # detrend
            signal = detrend(signal)

            # artifact removal
            signal = remove_artifacts(signal)

            # normalization
            signal = normalize(signal)

            # band filtering
            filtered = bandpass(signal, band_range[0], band_range[1], fs)

            # features
            psd_vals.append(compute_psd(filtered, fs, band_range))
            de_vals.append(compute_de(filtered))
            lds_vals.append(compute_lds(filtered))

        features[f"PSD_{band_name}"] = np.mean(psd_vals)
        features[f"DE_{band_name}"] = np.mean(de_vals)
        features[f"LDS_{band_name}"] = np.mean(lds_vals)

    rows.append({
        "Trial": i+1,
        "Subject": subject_id,
        "PSD_Alpha": features["PSD_Alpha"],
        "PSD_Beta": features["PSD_Beta"],
        "PSD_Gamma": features["PSD_Gamma"],
        "DE_Alpha": features["DE_Alpha"],
        "DE_Beta": features["DE_Beta"],
        "DE_Gamma": features["DE_Gamma"],
        "LDS_Alpha": features["LDS_Alpha"],
        "LDS_Beta": features["LDS_Beta"],
        "LDS_Gamma": features["LDS_Gamma"],
        "Gender": gender
    })

    if (i+1) % 500 == 0:
        print(f"{i+1} processed...")

# =========================
# SAVE
# =========================
out_df = pd.DataFrame(rows)
out_df.to_csv(output_file, index=False)

print("\nDONE ✅")
print("Total rows:", len(out_df)) 