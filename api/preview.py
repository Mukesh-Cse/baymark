"""Private public-data demo only. Never used by Compose."""

import os

os.environ["BAYMARK_PREVIEW"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"

from local import app as app  # noqa: E402
