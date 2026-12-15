"""The chaining pattern: a context object threaded through an ordered list of steps.

A ``Step`` reads what earlier steps produced on the shared ``PipelineContext`` and fills in
its own result. ``Pipeline.run`` calls the steps in order. This keeps the invoice/receipt
branch and the several outputs (text, classification, document, validation) in one place
that is easy to inspect, reorder, and extend.
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol, runtime_checkable

from app.pipeline.classification import DocumentClassification
from app.pipeline.gl_classification import GLClassification
from app.pipeline.validation import ValidationReport
from app.schemas import Invoice, Receipt

# Called before each step runs, with (step_number, total_steps, step_name).
ProgressCallback = Callable[[int, int, str], None]


@dataclass
class PipelineContext:
    """Carries the document through the pipeline; each step fills in its part."""

    file_path: Path
    text: str | None = None
    classification: DocumentClassification | None = None
    document: Invoice | Receipt | None = None
    validation: ValidationReport | None = None
    gl_classification: GLClassification | None = None

    # Progress tracking: where the run is right now, and which steps are finished.
    current_step: str | None = None
    completed_steps: list[str] = field(default_factory=list)


@runtime_checkable
class Step(Protocol):
    """One unit of work in the pipeline: take the context, return it updated."""

    name: str

    def __call__(self, ctx: PipelineContext) -> PipelineContext: ...


class Pipeline:
    """Runs an ordered list of steps, threading one context through them."""

    def __init__(self, steps: list[Step]) -> None:
        self.steps = steps

    def run(
        self,
        ctx: PipelineContext,
        *,
        verbose: bool = False,
        on_step: ProgressCallback | None = None,
    ) -> PipelineContext:
        """Run each step in order, reporting progress as it goes.

        Progress is exposed three ways:
        - live: ``on_step(number, total, name)`` is called before each step (or, if no
          callback is given and ``verbose`` is set, a ``[number/total] name`` line prints);
        - during: ``ctx.current_step`` holds the step now running;
        - after: ``ctx.completed_steps`` lists the steps that have finished.
        """
        total = len(self.steps)
        for number, step in enumerate(self.steps, start=1):
            ctx.current_step = step.name
            if on_step is not None:
                on_step(number, total, step.name)
            elif verbose:
                print(f"[{number}/{total}] {step.name}")
            ctx = step(ctx)
            ctx.completed_steps.append(step.name)
        ctx.current_step = None
        return ctx
