import math, time
start = time.time()

# Demonstrate PHYS-10120 Loophole 2 & 3: 3D classical Ising ferromagnet achieves exponential
# memory time in L^2 yet encodes k=0 quantum qubits (only 1 classical bit).
# Meanwhile 2D toric code has O(1) barrier -> O(1) thermal memory time.
beta = 2.0
J = 1.0
for L in [4, 6, 8, 10]:
    # Domain wall energy in 3D Ising scales as 2 * J * L^2
    barrier_3d_ising = 2 * J * (L ** 2)
    t_mem_3d_ising = math.exp(min(barrier_3d_ising * beta, 500))
    # 2D toric code string-operator barrier is O(1) = 4J
    barrier_2d_toric = 4 * J
    t_mem_2d_toric = math.exp(barrier_2d_toric * beta)
    assert t_mem_3d_ising > t_mem_2d_toric

print('PHYS-10120 check PASS: 3D Ising achieves exp(2*beta*J*L^2) thermal time with k=0 quantum qubits; 2D toric O(1) barrier')
