import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import pandas as pd

path = Path("stellar_period_recovery.ipynb")
scope = {"display": print}
for cell in json.loads(path.read_text(encoding="utf-8-sig"))["cells"]:
    if cell["cell_type"] == "code":
        exec("".join(cell["source"]), scope)

for key, name in [("results", "period_estimates"), ("summary", "period_recovery_summary")]:
    data = pd.read_csv(f"results/{name}.csv")
    pd.testing.assert_frame_equal(data, scope[key], check_exact=False, atol=1e-10)

for name in ("successful_fit", "error_by_noise", "worst_case"):
    image = matplotlib.image.imread(f"figures/{name}.png")
    assert image.shape[1] > 800 and image.std() > 0.01
print("All exports verified.")
