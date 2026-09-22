# Install the league wheels

Host this directory with `find-links/index.html` beside `dist/`, then run these two exact commands in the target environment:

```console
python -m pip install --find-links "https://OWNER.github.io/REPOSITORY/find-links/" "astroid==4.4.0.dev0+league.2"
python -m pip install --find-links "https://OWNER.github.io/REPOSITORY/find-links/" "pylint==4.1.0.dev0+league.2"
```

The distribution and import names remain `astroid` and `pylint`. The exact local pins select these wheel bytes and the Pylint wheel requires the matching Astroid wheel. For local validation, use:

```text
file:///opt/zkgolf/corpus/Leagues/scouts/RELEASE-GATES/wheels-final2/find-links/
```
