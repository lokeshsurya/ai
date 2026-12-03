# LAB 8: Implementation and Application of Differential Privacy

# Install required packages if needed:
# !pip install pandas numpy matplotlib

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ------------------------------------------------------------
# STEP 1: Create a sample dataset
# ------------------------------------------------------------

np.random.seed(42)

number_of_employees = 500

departments = ["HR", "IT", "Finance", "Sales"]
department_probabilities = [0.15, 0.35, 0.20, 0.30]

data = pd.DataFrame({
    "Employee_ID": range(1, number_of_employees + 1),
    "Department": np.random.choice(
        departments,
        size=number_of_employees,
        p=department_probabilities
    ),
    "Age": np.random.randint(21, 61, number_of_employees),
    "Salary": np.random.randint(25000, 100001, number_of_employees)
})

print("Sample dataset:")
print(data.head())

print("\nTotal number of records:", len(data))

# ------------------------------------------------------------
# STEP 2: Execute the original aggregate COUNT query
# ------------------------------------------------------------

true_counts = (
    data["Department"]
    .value_counts()
    .reindex(departments, fill_value=0)
)

print("\nOriginal aggregate query results:")
print(true_counts)

# ------------------------------------------------------------
# STEP 3: Define the Laplace mechanism
# ------------------------------------------------------------

def laplace_mechanism(true_count, epsilon, sensitivity=1):
    """
    Adds Laplace noise to a count.

    sensitivity = 1 because one employee can change
    one department count by at most 1.

    epsilon controls the privacy-accuracy trade-off:
    smaller epsilon -> more privacy, more noise
    larger epsilon -> less noise, less noise in results
    """
    noise_scale = sensitivity / epsilon
    noise = np.random.laplace(loc=0, scale=noise_scale)
    noisy_count = true_count + noise

    # Counts cannot be negative, so clip at zero.
    return max(0, noisy_count)

# ------------------------------------------------------------
# STEP 4: Apply differential privacy to aggregate counts
# ------------------------------------------------------------

epsilon = 1.0

private_counts = {
    department: laplace_mechanism(count, epsilon)
    for department, count in true_counts.items()
}

results = pd.DataFrame({
    "Department": departments,
    "True Count": [true_counts[d] for d in departments],
    "Differentially Private Count": [
        private_counts[d] for d in departments
    ]
})

print(f"\nDifferentially private results (epsilon = {epsilon}):")
print(results.round(2).to_string(index=False))

# ------------------------------------------------------------
# STEP 5: Compare privacy levels using different epsilon values
# ------------------------------------------------------------

epsilon_values = [0.1, 0.5, 1.0, 5.0]
comparison = {}

for eps in epsilon_values:
    noisy_values = [
        laplace_mechanism(count, eps)
        for count in true_counts
    ]
    comparison[f"Epsilon = {eps}"] = noisy_values

comparison_df = pd.DataFrame(
    comparison,
    index=departments
)

print("\nComparison for different epsilon values:")
print(comparison_df.round(2))

# ------------------------------------------------------------
# STEP 6: Visualize original and private aggregate counts
# ------------------------------------------------------------

x = np.arange(len(departments))
width = 0.35

plt.figure(figsize=(9, 5))
plt.bar(
    x - width / 2,
    results["True Count"],
    width,
    label="True Count"
)
plt.bar(
    x + width / 2,
    results["Differentially Private Count"],
    width,
    label="Private Count"
)

plt.xlabel("Department")
plt.ylabel("Number of Employees")
plt.title("Original vs Differentially Private Aggregate Counts")
plt.xticks(x, departments)
plt.legend()
plt.tight_layout()
plt.show()

# ------------------------------------------------------------
# STEP 7: Visualize the effect of epsilon
# ------------------------------------------------------------

comparison_df.plot(kind="bar", figsize=(10, 5))
plt.xlabel("Department")
plt.ylabel("Noisy Employee Count")
plt.title("Effect of Epsilon on Differentially Private Counts")
plt.xticks(rotation=0)
plt.legend(title="Privacy Budget")
plt.tight_layout()
plt.show()

# ------------------------------------------------------------
# STEP 8: Display a simple interpretation
# ------------------------------------------------------------

print("\nINTERPRETATION")
print("1. The true counts are the original aggregate query results.")
print("2. The private counts include randomly generated Laplace noise.")
print("3. A smaller epsilon (for example, 0.1) adds more noise.")
print("4. A larger epsilon (for example, 5.0) adds less noise.")
print("5. More noise generally gives stronger privacy but lower accuracy.")

print("\nCONCLUSION")
print(
    "The Laplace mechanism was applied to department-wise aggregate "
    "COUNT queries. The results show how differential privacy adds "
    "noise to aggregate outputs and how epsilon controls the "
    "privacy-accuracy trade-off."
)

