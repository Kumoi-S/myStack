"""Keep the original command available for callers of the Magpie tool."""
import runpy
from pathlib import Path


if __name__ == "__main__":
    skill = Path(__file__).resolve().parents[1] / "sources/mine/magpie-models"
    runpy.run_path(str(skill / "scripts/list_models.py"), run_name="__main__")
