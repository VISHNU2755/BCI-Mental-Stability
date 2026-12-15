import pandas as pd
import joblib
import json
import os
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

def main():
    print("PROGRAM STARTED", flush=True)

    os.makedirs("artifacts", exist_ok=True)

    # Load dataset
    dataset_path = "dataset/realtime_dataset_bci.csv"
    if not os.path.exists(dataset_path):
        print("ERROR: Dataset not found at", dataset_path, flush=True)
        return

    df = pd.read_csv(dataset_path)
    if df.empty:
        print("ERROR: Dataset is empty!", flush=True)
        return
    print("Original rows:", len(df), flush=True)

    # Sample 1280 rows
    df = df.sample(n=1280, random_state=42)
    print("Using rows:", len(df), flush=True)

    # Preprocessing
    df["Gender"] = df["Gender"].map({"male": 0, "female": 1})
    df = df.dropna()

    # Compute MSI (for statistics/visualization only)
    df["MSI"] = (df["PSD_Alpha"] + df["PSD_Beta"] + df["DE_Alpha"]) / \
                (df["PSD_Gamma"] + df["DE_Gamma"] + 0.001)

    # Threshold for visualization (not used in predictions)
    threshold = df["MSI"].mean() - df["MSI"].std()
    print("Threshold for visualization:", threshold, flush=True)

    # Male vs female MSI averages
    male_avg = df[df["Gender"] == 0]["MSI"].mean()
    female_avg = df[df["Gender"] == 1]["MSI"].mean()
    print(f"Average MSI - Male: {male_avg:.3f}, Female: {female_avg:.3f}", flush=True)

    # Graph
    plt.bar(["Male", "Female"], [male_avg, female_avg], color=["blue", "pink"])
    plt.ylabel("Average MSI")
    plt.title("Male vs Female Mental Stability")
    plt.savefig("artifacts/male_female_msi.png")
    plt.close()
    print("Graph saved as artifacts/male_female_msi.png", flush=True)

    # Features and target
    features = [
        "PSD_Alpha","PSD_Beta","PSD_Gamma",
        "DE_Alpha","DE_Beta","DE_Gamma",
        "LDS_Alpha","LDS_Beta","LDS_Gamma",
        "Gender"
    ]
    X = df[features]

    # Use **Random Forest to learn Mental_State directly**
    # Label for training: MSI >= threshold → 1 else 0 (optional for model learning)
    y = df["MSI"].apply(lambda x: 1 if x >= threshold else 0)

    # Train/Test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print("Train rows:", len(X_train), flush=True)
    print("Test rows:", len(X_test), flush=True)

    # Train Random Forest
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    print("Model trained successfully", flush=True)

    # Evaluate
    pred = model.predict(X_test)
    acc = accuracy_score(y_test, pred)
    print("Accuracy:", acc * 100, "%", flush=True)
    print("\nClassification Report:\n", flush=True)
    print(classification_report(y_test, pred), flush=True)

    # Save model + config (threshold saved for visualization)
    joblib.dump(model, "artifacts/model.pkl")
    config = {
        "features": features,
        "threshold": float(threshold),  # only for analysis
        "male_avg_MSI": float(male_avg),
        "female_avg_MSI": float(female_avg),
        "ai_tips": {
            "male": "Maintain regular sleep and moderate stress activities for better mental stability.",
            "female": "Balanced diet and short meditation sessions can improve mental stability."
        }
    }
    with open("artifacts/config.json", "w") as f:
        json.dump(config, f, indent=2)

    print("Model + config saved", flush=True)
    print("PROGRAM FINISHED", flush=True)
    input("Press Enter to exit…")

if __name__ == "__main__":
    main()