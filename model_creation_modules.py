# Made by José Miguel Santos-Roldan, November 25, 2026.
import numpy as np
import pandas as pd
from pyomo.environ import *

from data_loading import load_model_data

# 0. Variables (datasets)
candidates, demand, travel_times = load_model_data()
demand_pop = dict(zip(demand["CUSEC"], demand["Total"]))


# 1a. MCLP module
def build_mclp(covers: pd.DataFrame, demand_pop: dict[str, int]) -> ConcreteModel:
    """Same formulation as Step 4 packed in a function, so it can be rebuilt for any N. Q is a mutable Param."""
    m = ConcreteModel()
    m.bases = Set(initialize=covers.index.tolist())
    m.centroids = Set(initialize=covers.columns.tolist())
    m.demand = Param(m.centroids, initialize=demand_pop)
    m.Q = Param(initialize=1, mutable=True)
    m.x = Var(m.bases, domain=Binary)
    m.y = Var(m.centroids, domain=Binary)
    # Sparse c_ij: N_j = bases that reach j. Same constraint as sum_i c_ij x_i >= y_j, without the zero terms
    reach = {j: covers.index[covers[j]].tolist() for j in covers.columns}
    m.obj = Objective(expr=sum(m.demand[j] * m.y[j] for j in m.centroids), sense=maximize)
    m.max_bases = Constraint(expr=sum(m.x[i] for i in m.bases) <= m.Q)
    m.cover = Constraint(m.centroids, rule=lambda m, j: sum(m.x[i] for i in reach[j]) >= m.y[j])
    return m


# 1b. CMCLP module
def build_cmclp(covers: pd.DataFrame, demand_pop: dict[str, int], cap: float) -> ConcreteModel:
    """Same CMCLP as above packed in a function, so it can be rebuilt for any N. Q and C are mutable Params.

    Sparse: z_ij only exists for pairs with a_ij = 1 (t_ij <= N). That removes most of the 1.3M z_ij and
    turns the linking rule z_ij <= a_ij * x_i into z_ij <= x_i (the a_ij = 0 ones were forced to 0 anyway).
    """
    m = ConcreteModel()
    m.bases = Set(initialize=covers.index.tolist())
    m.centroids = Set(initialize=covers.columns.tolist())
    s = covers.stack()
    m.pairs = Set(initialize=s.index[s.to_numpy()].tolist(), dimen=2)  # [(i, j)] with a_ij = 1

    m.demand = Param(m.centroids, initialize=demand_pop)
    m.Q = Param(initialize=1, mutable=True)
    m.C = Param(initialize=cap, mutable=True)
    m.x = Var(m.bases, domain=Binary)
    m.z = Var(m.pairs, domain=NonNegativeReals)

    # Adjacency lists so every constraint only sums over existing pairs
    reach = {j: [] for j in m.centroids}  # N_j: bases within N of centroid j
    area = {i: [] for i in m.bases}       # centroids within N of base i
    for i, j in m.pairs:
        reach[j].append(i)
        area[i].append(j)

    def fraction_rule(m, j):
        # Unreachable centroid -> "0 <= 1" is a trivial constraint, Pyomo rejects it, so skip
        return sum(m.z[i, j] for i in reach[j]) <= 1 if reach[j] else Constraint.Skip

    def capacity_rule(m, i):
        return sum(m.demand[j] * m.z[i, j] for j in area[i]) <= m.C * m.x[i] if area[i] else Constraint.Skip

    m.obj = Objective(expr=sum(m.demand[j] * m.z[i, j] for i, j in m.pairs), sense=maximize)
    m.max_bases = Constraint(expr=sum(m.x[i] for i in m.bases) <= m.Q)
    m.fraction = Constraint(m.centroids, rule=fraction_rule)
    m.capacity = Constraint(m.bases, rule=capacity_rule)
    m.link = Constraint(m.pairs, rule=lambda m, i, j: m.z[i, j] <= m.x[i])
    return m


# 1c. MEXCLP module
def build_mexclp(covers: pd.DataFrame, demand_pop: dict[str, int], p: float, eps: float = 1e-6) -> ConcreteModel:
    """Same MEXCLP as above packed in a function, so it can be rebuilt for any N or p. Q is a mutable Param.

    Smaller than the model above, with the same optimum (up to eps):
    - K stops at the first k with p^k <= eps: all the discarded levels together add at most eps * population.
    - y_jk is continuous in [0, 1]: with x integer the right-hand side k_j is an integer, and the weights decrease
      with k, so the optimum fills the levels in order and y comes out 0/1 by itself.
    """
    k_max = int(np.ceil(np.log(eps) / np.log(p)))
    m = ConcreteModel()
    m.I = Set(initialize=covers.index.tolist())
    # Sparse c_ij: N_j = bases that reach j. Unreachable centroids have y = 0, so they are dropped
    reach = {j: covers.index[covers[j]].tolist() for j in covers.columns}
    m.J = Set(initialize=[j for j in covers.columns if reach[j]])
    m.K = RangeSet(1, k_max)

    m.Q = Param(initialize=1, mutable=True)
    m.x = Var(m.I, domain=NonNegativeIntegers)
    m.y = Var(m.J, m.K, bounds=(0, 1))

    m.obj = Objective(
        expr=sum((1 - p) * p ** (k - 1) * demand_pop[j] * m.y[j, k] for j in m.J for k in m.K), sense=maximize)
    m.max_ambulances = Constraint(expr=sum(m.x[i] for i in m.I) <= m.Q)
    m.cover = Constraint(
        m.J, rule=lambda m, j: sum(m.x[i] for i in reach[j]) >= sum(m.y[j, k] for k in m.K))
    return m

# 2. Model running
def run_model(model, solver):
    if model == "MCLP":
        model = build_mclp()
    return model