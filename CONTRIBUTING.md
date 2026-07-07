# Contributing

Thanks for helping improve this skill.

## Local Checks

```powershell
python -m compileall .\scripts
python .\scripts\markdown_to_questions.py .\examples\ocr-output -o .\examples\questions.sample.json
```

## Pull Request Guidelines

- Keep credentials out of commits.
- Use synthetic sample files.
- Keep Windows PowerShell examples compatible with PowerShell 5.1.
- Update `README.md` when command behavior changes.
- Include a short validation note in the pull request.
