
import pandas as pd
import matplotlib.pyplot as plt

#Leximi i rezultateve nga CSV
greedy = pd.read_csv(
    "experiments/results/greedy_benchmark.csv"
)

improved = pd.read_csv(
    "experiments/results/improved_greedy_benchmark.csv"
)

multi_start = pd.read_csv(
    "experiments/results/multi_start_benchmark.csv"
)

#Llogaritja e rezultateve
names = ["Greedy", "Improved Greedy", "Multi-Start"]

average_times = [
    greedy["Time (ms)"].mean(),
    improved["Time (ms)"].mean(),
    multi_start["Time (ms)"].mean()
]

best_fitness = [
    2.210996,
    improved["Fitness"].max(),
    multi_start["Fitness"].max()
]

average_fitness = [
    2.210996,
    improved["Fitness"].mean(),
    multi_start["Fitness"].mean()
]

#Grafiku i kohes mesatare
plt.figure(figsize=(9, 5))

plt.bar(names, average_times)

plt.title("Krahasimi i kohes mesatare te ekzekutimit")
plt.ylabel("Koha (ms)")
plt.xlabel("Algoritmi")

plt.tight_layout()
plt.savefig(
    "experiments/results/comparison_time.png"
)
plt.show()

#Grafiku i fitness-it me te mire
plt.figure(figsize=(9, 5))

plt.bar(names, best_fitness)

plt.title("Krahasimi i fitness-it me te mire")
plt.ylabel("Fitness")
plt.xlabel("Algoritmi")

plt.tight_layout()
plt.savefig(
    "experiments/results/comparison_best_fitness.png"
)
plt.show()

#Grafiku i fitness-it mesatar
plt.figure(figsize=(9, 5))

plt.bar(names, average_fitness)

plt.title("Krahasimi i fitness-it mesatar")
plt.ylabel("Fitness")
plt.xlabel("Algoritmi")

plt.tight_layout()
plt.savefig(
    "experiments/results/comparison_average_fitness.png"
)
plt.show()

# 6. Tabela perfundimtare
results = pd.DataFrame({
    "Algorithm": names,
    "Best Fitness": best_fitness,
    "Average Fitness": average_fitness,
    "Average Time (ms)": average_times
})

print("\nKRAHASIMI PERFUNDIMTAR")
print(results.to_string(index=False))

print("\nGrafiket u ruajten me sukses!")

