from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

import nbformat


@dataclass
class CellOutput:
    stdout: str = ""
    stderr: str = ""
    result: Any = None      # value of the last expression
    error: Any = None       # exception info, None if the cell succeeded

    @property
    def ok(self) -> bool:
        return not self.error


@dataclass
class Cell:
    source: str
    cell_type: str = "code"            # "code" or "markdown"
    output: CellOutput | None = None
    execution_count: int | None = None

    @property
    def is_code(self) -> bool:
        return self.cell_type == "code"


class Executor(Protocol):
    def execute(self, code: str) -> CellOutput: ...


class Notebook:
    def __init__(self, cells: list[Cell] | None = None):
        self.cells: list[Cell] = cells or []
        self._exec_counter = 0

    # ---- creating ----
    @classmethod
    def from_code(cls, code: str) -> Notebook:
        """A notebook with a single code cell (your 'code block' case)."""
        return cls([Cell(source=code)])

    @classmethod
    def from_file(cls, path: str | Path) -> Notebook:
        nb = nbformat.read(str(path), as_version=4)
        return cls([Cell(source=c.source, cell_type=c.cell_type) for c in nb.cells
                    if c.cell_type in ("code", "markdown")])

    # ---- editing ----
    def _check(self, index: int) -> None:
        if not 0 <= index < len(self.cells):
            raise IndexError(f"Cell index {index} out of range (0..{len(self.cells) - 1})")

    def add_cell(self, source: str, cell_type: str = "code", index: int | None = None) -> Cell:
        cell = Cell(source=source, cell_type=cell_type)
        if index is None:
            self.cells.append(cell)
        else:
            self.cells.insert(index, cell)
        return cell

    def set_source(self, index: int, source: str) -> None:
        self._check(index)
        cell = self.cells[index]
        cell.source = source
        cell.output = None             # stale output no longer matches the code
        cell.execution_count = None

    def replace_in_cell(self, index: int, old: str, new: str) -> None:
        self._check(index)
        source = self.cells[index].source
        if old not in source:
            raise ValueError(f"{old!r} not found in cell {index}")
        self.set_source(index, source.replace(old, new))

    def delete_cell(self, index: int) -> Cell:
        self._check(index)
        return self.cells.pop(index)

    # ---- running ----
    def run_cell(self, index: int, executor: Executor) -> CellOutput:
        self._check(index)
        cell = self.cells[index]
        if not cell.is_code:
            raise ValueError(f"Cell {index} is a {cell.cell_type} cell, not code")
        self._exec_counter += 1
        cell.output = executor.execute(cell.source)
        cell.execution_count = self._exec_counter
        return cell.output

    def run_all(self, executor: Executor, stop_on_error: bool = True) -> list[CellOutput]:
        outputs = []
        for i, cell in enumerate(self.cells):
            if not cell.is_code:
                continue
            out = self.run_cell(i, executor)
            outputs.append(out)
            if not out.ok and stop_on_error:
                break
        return outputs

    # ---- saving ----
    def to_nbformat(self) -> nbformat.NotebookNode:
        v4 = nbformat.v4
        nb_cells = []
        for c in self.cells:
            if not c.is_code:
                nb_cells.append(v4.new_markdown_cell(c.source))
                continue
            outputs = []
            if c.output:
                if c.output.stdout:
                    outputs.append(v4.new_output("stream", name="stdout", text=c.output.stdout))
                if c.output.stderr:
                    outputs.append(v4.new_output("stream", name="stderr", text=c.output.stderr))
                if c.output.result is not None:
                    outputs.append(v4.new_output(
                        "execute_result",
                        data={"text/plain": str(c.output.result)},
                        execution_count=c.execution_count,
                    ))
                if c.output.error:
                    outputs.append(v4.new_output(
                        "error", ename="Error", evalue=str(c.output.error), traceback=[]
                    ))
            nb_cells.append(v4.new_code_cell(
                c.source, outputs=outputs, execution_count=c.execution_count
            ))
        return v4.new_notebook(cells=nb_cells)

    def save(self, path: str | Path) -> None:
        nbformat.write(self.to_nbformat(), str(path))