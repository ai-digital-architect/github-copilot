---
name: Python Package Template
description: Reference template for Python package scaffolding.
---

## Structure

```
<package_name>/
├── __init__.py       # Public API exports
├── models.py         # Data models
├── <package_name>.py # Main implementation
└── tests/
    └── test_<package_name>.py
```

## __init__.py

Export only the public API using `__all__`.