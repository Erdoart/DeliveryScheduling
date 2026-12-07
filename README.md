# ESA Delivery Scheduling Optimization

## Project Overview

This project focuses on solving the **ESA SpOC GECCO 2022 Delivery Scheduling Challenge** using heuristic and metaheuristic optimization algorithms.

The objective is to develop and compare different algorithms for scheduling asteroid deliveries to robotic processing stations in the TRAPPIST-1 system.

The project was developed as part of the **Design and Analysis of Algorithms** course.

Official challenge:
https://optimize.esa.int/challenge/spoc-delivery-scheduling/p/delivery-scheduling?utm_source=chatgpt.com

## 1. Problem Description

The challenge involves scheduling deliveries from:

- **340 asteroids**
- **12 robotic processing stations**
- **80-day planning horizon**
- **3 different materials: A, B, and C**

Each asteroid can have multiple delivery opportunities for different stations. Every opportunity contains:

- Arrival time
- Material A quantity
- Material B quantity
- Material C quantity

The main objective is to **maximize the minimum amount of material across all stations and all three material types**.

Since there are 12 stations and 3 materials, the objective considers 36 material totals.

The schedule must satisfy the constraints defined by the official ESA evaluator, including:

- Every asteroid must be represented exactly once in the solution.
- Asteroids that are not selected for delivery are represented with `station_id = 0`.
- Each assignment must correspond to a valid asteroid, station, and delivery opportunity.

- Station operating windows must remain within the 80-day planning horizon.
- Consecutive station operating windows must respect the required minimum gap.
- Every assigned asteroid must arrive within the operating window of its assigned station.

## 2. Algorithms Implemented

Four optimization approaches were implemented and evaluated.

### 2.1 Greedy Algorithm

The Greedy algorithm constructs a solution by repeatedly selecting the best available delivery opportunity.

At each step, it evaluates how assigning an asteroid affects the distribution of materials across all stations.

The algorithm aims to improve the balance between material quantities while assigning each asteroid at most once.

### 2.2 Improved Greedy Algorithm

The Improved Greedy algorithm extends the original Greedy approach by introducing randomization.

Instead of always selecting the single best candidate, it randomly selects from a small group of high-scoring candidates.

This allows the algorithm to explore different possible solutions and reduce dependence on a single deterministic selection path.

### 2.3 Multi-Start Algorithm

The Multi-Start approach combines the original Greedy solution with multiple Improved Greedy executions.

It runs several attempts using different random seeds and keeps the best feasible solution found.

The purpose is to increase the probability of finding a better solution through repeated independent searches.

### 2.4 Simulated Annealing

Simulated Annealing is a metaheuristic optimization algorithm inspired by the physical annealing process.

It explores neighboring solutions by modifying asteroid-to-station assignments, delivery opportunities, and station operating windows. This allows the algorithm to optimize both the distribution of asteroids among stations and the timing of station operations.

Unlike Greedy algorithms, Simulated Annealing can sometimes accept a worse solution with a certain probability. This allows it to explore different regions of the search space and potentially escape local optima.

The algorithm gradually reduces its temperature during the search, making the acceptance of worse solutions less likely over time.

## 3. Experimental Results

The algorithms were evaluated through benchmark experiments.

The following table presents the best fitness, average fitness, and average execution time obtained during the experiments.

A higher fitness value represents a better solution because the objective is to maximize the minimum material quantity.

| Algorithm           | Best Fitness | Average Fitness | Average Execution Time |
| ------------------- | -----------: | --------------: | ---------------------: |
| Greedy              |     2.210996 |        2.210996 |              808.87 ms |
| Improved Greedy     |     2.210996 |        1.737178 |              597.16 ms |
| Multi-Start         |     2.210996 |        2.210996 |           16,980.99 ms |
| Simulated Annealing | **5.176459** |        2.883058 |           36,522.23 ms |

### 3.1 Results Analysis

The experimental results show that:

- Greedy provides a fast baseline solution.
- Improved Greedy introduces randomness and explores alternative assignments, but did not improve the best baseline result in these experiments.
- Multi-Start required more execution time, but did not find a better solution than the original Greedy baseline in the performed experiments.
- Simulated Annealing achieved the highest fitness value among the tested algorithms.

Simulated Annealing obtained a best fitness of **5.176459**, which is significantly higher than the best result obtained by the other approaches.

Although it required more execution time, it provided the best solution found during the experiments.

## 4. Best Solution

The best solution was obtained using the **Simulated Annealing algorithm** with random seed 6.

The final solution contains:

| Description          |       Result |
| -------------------- | -----------: |
| Best Fitness         | **5.176459** |
| Assigned Asteroids   |          281 |
| Unassigned Asteroids |           59 |
| Number of Stations   |           12 |
| Planning Horizon     |      80 days |

The solution was saved in the file:

`best_solution.json`

This file contains the selected asteroid assignments, station operating windows, material totals, fitness value, and ESA evaluator validation results.

### 4.1 ESA Evaluator Validation

The final solution was checked using the official ESA evaluator included in the project.

| Validation Measure      |    Result |
| ----------------------- | --------: |
| Equality Constraint 1   |         0 |
| Equality Constraint 2   |         0 |
| Inequality Constraint 1 | -0.051268 |
| Inequality Constraint 2 |         0 |

The validation results confirm that:

- Both equality constraints are satisfied.
- Both inequality constraints are non-positive.
- No invalid delivery arrivals were detected.

Therefore, the saved solution is feasible according to the ESA evaluator.

**Note:** The ESA evaluator returns the negative of the objective value because it is formulated as a minimization problem. For easier interpretation, this project presents fitness as a positive value.

## 5. Project Structure

```text
DeliveryScheduling/
│
├── data/
│   └── candidates.txt
│
├── experiments/
│   ├── benchmark.py
│   ├── benchmark_improved_greedy.py
│   ├── benchmark_multi_start.py
│   ├── benchmark_simulated_annealing.py
│   ├── compare_algorithms.py
│   └── results/
│
├── src/
│   ├── data_loader.py
│   ├── evaluator.py
│   ├── greedy.py
│   ├── improved_greedy.py
│   ├── multi_start_greedy.py
│   └── simulated_annealing.py
│
├── tests/
│   ├── test_data_loader.py
│   ├── test_evaluator.py
│   └── test_greedy.py
│
├── best_solution.json
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

## 6. Technologies and Tools

The project was developed using:

- **Python** – Main programming language.
- **NumPy** – Numerical operations and calculations.
- **Matplotlib** – Benchmark visualization and comparison charts.
- **Pytest** – Automated testing.
- **ESA Evaluator** – Validation and evaluation of generated solutions.
- **Git and GitHub** – Version control and project management.

## 7. Installation

Clone the repository:

```bash
git clone https://github.com/Erdoart/DeliveryScheduling.git
```

Navigate to the project directory:

```bash
cd DeliveryScheduling
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## 8. Running the Project

To execute the main program:

```bash
python main.py
```

On Windows, you can also use:

py main.py

The program runs the configured Simulated Annealing algorithm, evaluates the generated solution using the ESA evaluator, and saves the best feasible solution in:

```text
best_solution.json
```

## 9. Running Benchmark Experiments

The benchmark scripts can be executed individually.

Run the Greedy benchmark:

```bash
python -m experiments.benchmark
```

Run the Improved Greedy benchmark:

```bash
python -m experiments.benchmark_improved_greedy
```

Run the Multi-Start benchmark:

```bash
python -m experiments.benchmark_multi_start
```

Run the Simulated Annealing benchmark:

```bash
python -m experiments.benchmark_simulated_annealing
```

Generate algorithm comparison charts:

```bash
python -m experiments.compare_algorithms
```

Benchmark results and generated charts are stored in:

```text
experiments/results/
```

## 10. Running Tests

To execute the automated test suite:

```bash
pytest
```

On Windows, you can also run:

py -m pytest

The latest recorded test result:

```text
9 passed
```

All nine tests passed successfully during the latest recorded test execution.

## 11. Conclusion

This project demonstrates the implementation and comparison of different optimization algorithms for a complex scheduling problem.

The experiments showed that the Greedy-based approaches provide relatively fast solutions, while Simulated Annealing achieved a significantly better objective value.

The best solution obtained a fitness of **5.176459** and successfully passed the ESA evaluator's feasibility checks.

The results demonstrate the importance of algorithm selection, experimentation, and performance evaluation when solving optimization problems.

---

**Course:** Design and Analysis of Algorithms

**Project:** ESA SpOC GECCO 2022 Delivery Scheduling Challenge
