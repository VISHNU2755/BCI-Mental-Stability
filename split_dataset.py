import pandas as pd
from sklearn.model_selection import train_test_split

print("PROGRAM STARTED")

# =========================
# LOAD TWO DATASETS
# =========================
male_df = pd.read_csv("extracted_manojsir_dataset.csv")
female_df = pd.read_csv("extracted_ishu_dataset.csv")

print("Male rows:", len(male_df))
print("Female rows:", len(female_df))

# =========================
# COMBINE
# =========================
df = pd.concat([male_df, female_df], ignore_index=True)

print("Total combined rows:", len(df))

# =========================
# CLEAN GENDER
# =========================
df["Gender"] = df["Gender"].astype(str).str.strip().str.lower()

print("Gender counts before encoding:")
print(df["Gender"].value_counts(dropna=False))

# =========================
# CALCULATE MSI
# =========================
df["MSI"] = (
    df["PSD_Alpha"] +
    df["PSD_Beta"] +
    df["DE_Alpha"]
) / (df["PSD_Gamma"] + df["DE_Gamma"] + 0.001)

# =========================
# CREATE THRESHOLD + LABEL
# =========================
threshold = df["MSI"].mean() - df["MSI"].std()
print("Threshold:", threshold)

df["Mental_State"] = df["MSI"].apply(lambda x: 1 if x >= threshold else 0)

print("Mental state counts:")
print(df["Mental_State"].value_counts())

# =========================
# SHUFFLE
# =========================
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

# =========================
# SPLIT 80 / 20
# =========================
train_df, test_df = train_test_split(
    df,
    test_size=0.2,
    random_state=42,
    stratify=df["Mental_State"]
)

# reset index
train_df = train_df.reset_index(drop=True)
test_df = test_df.reset_index(drop=True)

# =========================
# SAVE
# =========================
train_df.to_csv("train_data.csv", index=False)
test_df.to_csv("test_data.csv", index=False)

print("Train rows:", len(train_df))
print("Test rows:", len(test_df))
print("PROGRAM FINISHED")