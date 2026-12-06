"""House price estimator: quantile gradient boosting with conformal intervals."""
import os

# Models are small; OpenMP oversubscription on shared/containerised CPUs made fits/predicts
# 1000x slower in testing, so default to one thread (must be set before sklearn loads).
os.environ.setdefault("OMP_NUM_THREADS", "1")
