"""Tiny helper for the graded cells: compares your answers with the values the notebook measured."""


def check(answers: dict, correct: dict, tol: float = 0.05) -> bool:
    """Compare each answer with the correct value. Numbers may differ by ``tol``; ``None`` means not answered yet."""
    all_ok = True
    for name, truth in correct.items():
        given = answers.get(name)
        if given is None:
            print(f"[ ] {name}: not answered yet")
            all_ok = False
            continue
        if isinstance(truth, float):
            ok = abs(float(given) - truth) <= tol
        elif isinstance(truth, (tuple, list)):
            ok = tuple(given) == tuple(truth)
        else:
            ok = given == truth
        print(f"[{'x' if ok else '!'}] {name}: {'correct' if ok else 'not yet, try again'}")
        all_ok &= ok
    print("All correct." if all_ok else "Edit your answers and run the cell again.")
    return all_ok
