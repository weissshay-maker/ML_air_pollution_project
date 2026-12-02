"""Run the checkpoint using the Python environment that starts this script."""

import json
import os
import sys
import tempfile
from pathlib import Path

import nbformat
from nbclient import NotebookClient

project_root = Path(__file__).resolve().parent
notebook_path = project_root / "ML_final_project.ipynb"
notebook = nbformat.read(notebook_path, as_version=4)

with tempfile.TemporaryDirectory(prefix="pm25_kernel_") as temporary_directory:
    kernel_directory = Path(temporary_directory) / "kernels" / "pm25_checkpoint"
    kernel_directory.mkdir(parents=True)
    kernel_specification = {
        "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
        "display_name": "PM2.5 checkpoint environment",
        "language": "python",
    }
    kernel_path = kernel_directory / "kernel.json"
    kernel_path.write_text(json.dumps(kernel_specification), encoding="utf-8")
    previous_jupyter_path = os.environ.get("JUPYTER_PATH", "")
    os.environ["JUPYTER_PATH"] = os.pathsep.join(
        [temporary_directory, previous_jupyter_path]
    )
    client = NotebookClient(
        notebook,
        timeout=600,
        kernel_name="pm25_checkpoint",
        resources={"metadata": {"path": str(project_root)}},
    )
    client.execute()

nbformat.write(notebook, notebook_path)
print(f"Executed {notebook_path} with {sys.executable}")
