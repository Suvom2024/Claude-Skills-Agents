# ANSYS Automation Notes

Choose the automation surface by product:

- Mechanical APDL/MAPDL: APDL input files, batch solve, PyMAPDL.
- Workbench/Mechanical: Workbench scripting and project automation where available.
- Fluent: journals, TUI commands, Python interfaces where available.
- Electronics/AEDT: PyAEDT and project scripts where available.

Useful artifacts:

- APDL command files and solver input decks
- Workbench project files
- Fluent journals/case/data files
- Python scripts using PyAnsys packages
- solver logs, result files, plots, and exported reports

Capability checks:

```bash
which runwb2
which ansys
python -c "import ansys.mapdl.core"
python -c "import ansys.aedt.core"
```

Confirm the product family before generating scripts; ANSYS product APIs are not interchangeable.
