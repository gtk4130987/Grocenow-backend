import os
from pathlib import Path

exclude = {'__pycache__', 'venv', '.venv', 'env', '.git'}

def tree(dir, prefix=''):
    contents = sorted(Path(dir).iterdir(), key=lambda x: (x.is_file(), x.name))
    for i, path in enumerate(contents):
        if path.name in exclude: continue
        print(prefix + ('└── ' if i == len(contents)-1 else '├── ') + path.name)
        if path.is_dir():
            tree(path, prefix + ('    ' if i == len(contents)-1 else '│   '))

tree('.')
