import time
import numpy as np
import pandas as pd


def main():
    # 1. Load dataset into a Pandas DataFrame
    df = pd.read_csv("titanic_sample.csv")
    print("=== 1. ORIGINAL DATASET INSPECTION ===")
    print(f"Shape: {df.shape}")
    print("Data Types:")
    print(df.dtypes.to_string())
    print(f"\nMissing Values per Column:\n{df.isnull().sum()[df.isnull().sum() > 0].to_string()}")
    print(f"Duplicate Rows Found: {df.duplicated().sum()}")

    # 2. Remove duplicates
    df = df.drop_duplicates().copy()

    # 3. Fix incorrect data types (convert 'Fare' to numeric, coercing invalid strings)
    df["Fare"] = pd.to_numeric(df["Fare"], errors="coerce")
    df["Survived"] = df["Survived"].astype(int)
    df["Pclass"] = df["Pclass"].astype(int)

    # 4. Handle missing values (median for numeric, mode for categorical)
    df["Age"] = df["Age"].fillna(df["Age"].median())
    df["Fare"] = df["Fare"].fillna(df["Fare"].median())
    df["Embarked"] = df["Embarked"].fillna(df["Embarked"].mode()[0])

    print("\n=== 2. AFTER DATA CLEANING ===")
    print(f"Cleaned Shape: {df.shape}")
    print(f"Total Missing Values: {df.isnull().sum().sum()}")
    print(f"Total Duplicate Rows: {df.duplicated().sum()}")
    print(f"Fare dtype: {df['Fare'].dtype}")

    # 5. Filter & Sort
    adult_survivors = df[(df["Survived"] == 1) & (df["Age"] >= 18)].sort_values(
        by="Fare", ascending=False
    )
    print("\n=== 3. FILTERED & SORTED (Adult Survivors, Sorted by Fare Desc) ===")
    print(adult_survivors[["PassengerId", "Name", "Pclass", "Age", "Fare"]].to_string(index=False))

    # 6. Group & Aggregate
    grouped = df.groupby("Pclass").agg(
        Passengers=("PassengerId", "count"),
        Survival_Rate=("Survived", lambda s: round(s.mean() * 100, 1)),
        Avg_Age=("Age", lambda s: round(s.mean(), 1)),
        Avg_Fare=("Fare", lambda s: round(s.mean(), 2)),
    )
    print("\n=== 4. GROUPED & AGGREGATED BY PASSENGER CLASS ===")
    print(grouped.to_string())

    # 7. NumPy Vectorized Calculation vs Equivalent Python Loop
    n = 500_000
    rng = np.random.default_rng(42)
    arr_a = rng.uniform(1.0, 100.0, size=n)
    arr_b = rng.uniform(1.0, 100.0, size=n)
    list_a = arr_a.tolist()
    list_b = arr_b.tolist()

    start_loop = time.perf_counter()
    loop_result = [a * b + (a ** 0.5) for a, b in zip(list_a, list_b)]
    loop_time = time.perf_counter() - start_loop

    start_vec = time.perf_counter()
    vec_result = arr_a * arr_b + np.sqrt(arr_a)
    vec_time = time.perf_counter() - start_vec

    print("\n=== 5. PERFORMANCE: NUMPY VECTORIZATION VS PYTHON LOOP ===")
    print(f"Elements processed : {n:,}")
    print(f"Python loop time   : {loop_time:.5f} sec")
    print(f"NumPy vector time  : {vec_time:.5f} sec")
    print(f"Speedup factor     : {loop_time / vec_time:.2f}x faster")
    print(f"Results match      : {np.allclose(loop_result, vec_result)}")


if __name__ == "__main__":
    main()
