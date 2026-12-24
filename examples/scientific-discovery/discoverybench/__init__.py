"""Local Scientific Discovery benchmark. Public graph protocol 1.0."""
import os

# This runs before numerical imports in both public and private worker entrypoints.
for _thread_option in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_thread_option]='1'
__version__ = '1.0.5'
