# Install the league wheels

Run these two exact commands in the target environment:

```console
python -m pip install --find-links "https://slopdealer.github.io/Dealer-Style-Pylint/wheels/find-links/" "astroid==4.4.0.dev0+league.3"
python -m pip install --find-links "https://slopdealer.github.io/Dealer-Style-Pylint/wheels/find-links/" "pylint==4.1.0.dev0+league.3"
```

The distribution and import names remain `astroid` and `pylint`; the existing `pylint`, `pylint-config`, `pyreverse`, and `symilar` commands remain available. Exact pins are intentional: the local labels identify these release bytes, and the Pylint wheel requires the matching Astroid wheel.

Offline, from a clone of this repository, point `--find-links` at the wheel directory instead (same pins):

```console
python -m pip install --find-links ./wheels/dist "astroid==4.4.0.dev0+league.3"
python -m pip install --find-links ./wheels/dist "pylint==4.1.0.dev0+league.3"
```
