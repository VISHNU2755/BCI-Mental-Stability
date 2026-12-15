import pandas as pd
import joblib
import json
import os

def main():
    print("LOADING MODEL + CONFIG", flush=True)

    # Load model + config
    if not os.path.exists("artifacts/model.pkl") or not os.path.exists("artifacts/config.json"):
        print("ERROR: Model or config not found!", flush=True)
        return

    model = joblib.load("artifacts/model.pkl")
    with open("artifacts/config.json", "r") as f:
        config = json.load(f)

    features = config["features"]
    threshold = config["threshold"]  # for stats/visualization only

    # Ask user for CSV file path
    dataset_path = input("Enter path of dataset CSV to test: ").strip()
    if not os.path.exists(dataset_path):
        print(f"ERROR: Dataset not found at {dataset_path}")
        return

    # Load new dataset
    df_new = pd.read_csv(dataset_path)

    # Preprocessing
    if "Gender" in df_new.columns:
        df_new["Gender"] = df_new["Gender"].map({"male": 0, "female": 1})
    df_new = df_new.dropna()

    # Compute MSI (for visualization only)
    df_new["MSI"] = (df_new["PSD_Alpha"] + df_new["PSD_Beta"] + df_new["DE_Alpha"]) / \
                    (df_new["PSD_Gamma"] + df_new["DE_Gamma"] + 0.001)

    # Predict mental state using trained Random Forest
    X_new = df_new[features]
    df_new["Predicted_State"] = model.predict(X_new)

    # Show first few rows
    print("\nPredictions completed:\n")
    print(df_new[["Gender", "MSI", "Predicted_State"]].head())

    # Optional: male/female MSI stats
    if "Gender" in df_new.columns:
        male_avg = df_new[df_new["Gender"] == 0]["MSI"].mean()
        female_avg = df_new[df_new["Gender"] == 1]["MSI"].mean()
        print(f"\nNew Data MSI - Male: {male_avg:.3f}, Female: {female_avg:.3f}")

    input("\nPress Enter to exit…")

if __name__ == "__main__":
    main()