"""Check one project from the terminal: python -m zonara samples/cottage.json"""

import sys
from pathlib import Path

from pydantic import ValidationError

from .checks import check_project, load_rulebook
from .models import Project


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        project = Project.model_validate_json(Path(sys.argv[1]).read_text(encoding="utf-8"))
        rulebook = load_rulebook()
        report = check_project(project, rulebook)
    except FileNotFoundError:
        sys.exit(f"File not found: {sys.argv[1]}")
    except ValidationError as error:
        lines = [f"  {'.'.join(map(str, e['loc'])) or 'project'}: {e['msg']}" for e in error.errors()]
        sys.exit("Please fix these facts:\n" + "\n".join(lines))
    except ValueError as error:
        sys.exit(str(error))

    print(f"{report.status.upper()}: {report.message}\n")
    for r in report.results:
        print(f"[{r.status}] {r.name} (SMC {r.section})\n    {r.message}")
        if r.fix:
            print(f"    To pass: {r.fix}")
        print(f"    {r.source_url}")
    checked = rulebook["later_ordinances"]["last_passed_on"]
    print(f"\nRules saved on {rulebook['frozen_on']}. No change found in ordinances up to {checked}.")
    print("Not city approval or legal advice.")


main()
