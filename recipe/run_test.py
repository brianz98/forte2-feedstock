# Smoke test: a non-relativistic and a relativistic CI on H2, which call dgemm_ and
# zgemm_ through whichever BLAS implementation the test environment installed.
from forte2 import CI, CISolver, GHF, RHF, RelCISolver, SpinorUpcaster, State, System

E_FCI = -1.096071975854  # H2/STO-6G at R = 2 bohr

system = System(
    xyz="H 0.0 0.0 0.0\nH 0.0 0.0 2.0",
    basis_set="sto-6g",
    auxiliary_basis_set="cc-pVTZ-JKFIT",
    unit="bohr",
)

rhf = RHF(charge=0, e_tol=1e-12)(system)
ci = CI(CISolver(State(system=system, multiplicity=1, ms=0.0), active_orbitals=[0, 1]))(rhf)
ci.run()
assert abs(ci.E_ci[0] - E_FCI) < 1e-8, ci.E_ci[0]

ghf = GHF(charge=0, e_tol=1e-12)(system)
relci = CI(RelCISolver(nel=2, active_orbitals=4))(SpinorUpcaster()(ghf))
relci.run()
assert abs(relci.E_ci[0] - E_FCI) < 1e-8, relci.E_ci[0]
