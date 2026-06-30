# Publishing Notes

## Before publishing

- review package metadata in `pyproject.toml`
- ensure no repository-specific datasets are bundled
- verify the example pipeline still runs
- run the test suite
- check the generated manifest and quality report

## Suggested first release checklist

1. Confirm license and README are final.
2. Tag a release version.
3. Build the package:

```bash
python -m pip install --upgrade build
python -m build
```

4. Upload with your preferred publishing workflow.

## Scope reminder

This repository should remain a framework scaffold. If a stage starts to encode
project-specific business meaning, it belongs in an extension package or a separate
implementation repository.
