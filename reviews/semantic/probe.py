from __future__ import annotations

import gc
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import tokenize
import traceback
from types import SimpleNamespace


TMP_ROOT = Path(os.environ["SEMANTIC_TMP"])


def names(items) -> list[str]:
    return [getattr(item, "name", type(item).__name__) for item in items]


def mro_mutation() -> dict:
    import astroid
    from astroid.context import InferenceContext

    module = astroid.parse(
        "class A: pass\nclass C: pass\nclass B(A): pass\n", module_name="m"
    )
    klass = module["B"]
    before = names(klass.mro())
    klass.bases = [module["C"]]
    after_default = names(klass.mro())
    after_context = names(klass.mro(context=InferenceContext()))
    return {
        "before": before,
        "after_default": after_default,
        "after_fresh_context": after_context,
        "stale_after_public_node_write": after_default != after_context,
        "cache_present": "_mro_context_free" in klass.__dict__,
    }


def exception_instance_memo() -> dict:
    import astroid
    from astroid.context import InferenceContext

    module = astroid.parse(
        "class Plain: pass\n"
        "class Trouble(Exception): pass\n"
        "class B(Plain): pass\n",
        module_name="exception_memo",
    )
    klass = module["B"]
    before = type(klass.instantiate_class()).__name__
    klass.bases = [module["Trouble"]]
    # Isolate the derived exception boolean from the independently stale MRO
    # memo: force the next linearisation itself to be fresh while retaining the
    # warmed `_is_exception_subclass` value.
    klass.__dict__.pop("_mro_context_free", None)
    fresh_mro = names(klass.mro(context=InferenceContext()))
    after = type(klass.instantiate_class()).__name__
    return {
        "before": before,
        "after_public_bases_write": after,
        "fresh_mro": fresh_mro,
        "exception_memo_present": "_is_exception_subclass" in klass.__dict__,
        "stale_after_public_node_write": after != "ExceptionInstance",
    }


def mro_chain() -> dict:
    import astroid

    module = astroid.parse("class A: pass\nclass B: pass\n", module_name="cycle")
    a, b = module["A"], module["B"]
    a.bases = [b]
    b.bases = [a]
    scoped = sys.modules[type(a).__module__]
    counter_name = "_MRO_CHAIN_CUTS"
    before = getattr(scoped, counter_name, None)

    def outcome(node):
        try:
            return {"kind": "return", "mro": names(node.mro())}
        except Exception as exc:  # exact exception kind is part of the receipt
            return {"kind": "raise", "exception": type(exc).__name__}

    rows = {"A": outcome(a), "B": outcome(b)}
    after = getattr(scoped, counter_name, None)
    return {
        "rows": rows,
        "chain_cut_counter_before": before,
        "chain_cut_counter_after": after,
        "chain_guard_exercised": None if before is None else after > before,
    }


def assignattr_order() -> dict:
    import astroid

    source = (
        "class A:\n def f(self):\n"
        "  (self if [None for self.x in (1,)] else self).x = 2\n"
    )
    klass = astroid.parse(source)["A"]
    return {
        "columns": [node.col_offset for node in klass.instance_attrs["x"]],
        "values": [
            getattr(value, "value", type(value).__name__)
            for value in klass.instantiate_class().igetattr("x")
        ],
    }


def pathrestore_headroom() -> dict:
    import astroid
    from astroid.context import InferenceContext

    class ChildContext(InferenceContext):
        pass

    def best_for(context_type, limit: int) -> int:
        module = astroid.parse("class A: pass\nclass B(A): pass\n")

        def tip(_node, _context=None):
            yield module["A"]

        module["B"].bases[0]._explicit_inference = tip

        def pad(depth, context):
            if depth:
                return pad(depth - 1, context)
            return names(module["B"].ancestors(recurs=False, context=context))

        best = -1
        for padding in range(limit - 30, limit - 7):
            try:
                pad(padding, context_type())
            except RecursionError:
                continue
            best = padding
        return best

    saved = sys.getrecursionlimit()
    rows = {}
    try:
        for limit in (60, 80, 100):
            sys.setrecursionlimit(limit)
            rows[str(limit)] = {
                "exact": best_for(InferenceContext, limit),
                "subclass": best_for(ChildContext, limit),
            }
    finally:
        sys.setrecursionlimit(saved)
    return rows


def compare_explicit_tip() -> dict:
    import astroid
    from pylint.checkers.base.basic_checker import BasicChecker

    captured = []

    class Linter:
        def add_message(self, msgid, *args, **kwargs):
            captured.append(msgid)

    checker = object.__new__(BasicChecker)
    checker.linter = Linter()
    owner = astroid.parse("if left == right:\n    pass\n").body[0]
    replacement = astroid.parse("value = 1\n")
    owner.test._explicit_inference = lambda _node, _context=None: iter([replacement])
    checker._check_using_constant_test(owner, owner.test)
    return {"messages": captured, "tip_installed": owner.test._explicit_inference is not None}


def _run_lint_with_rare_transform(mode: str) -> dict:
    work = Path(tempfile.mkdtemp(prefix=f"rare-{mode}-", dir=TMP_ROOT))
    target = work / "target.py"
    target.write_text("def f():\n    print(x)\n    pass\n", encoding="utf-8")
    plugin = work / f"rare_{mode}.py"
    if mode == "inplace":
        body = '''
from astroid import MANAGER, nodes
def mutate(node):
    old = node.body[-1]
    node.body[-1] = nodes.Global(
        names=["x"], lineno=old.lineno, col_offset=old.col_offset,
        end_lineno=old.end_lineno, end_col_offset=old.end_col_offset, parent=node,
    )
    return None
def predicate(node): return node.name == "f"
def register(linter): MANAGER.register_transform(nodes.FunctionDef, mutate, predicate)
'''
    else:
        body = '''
from astroid import MANAGER, nodes
class PluginGlobal(nodes.Global): pass
def replace(node):
    return PluginGlobal(
        names=["x"], lineno=node.lineno, col_offset=node.col_offset,
        end_lineno=node.end_lineno, end_col_offset=node.end_col_offset, parent=node.parent,
    )
def predicate(node): return node.lineno == 3
def register(linter): MANAGER.register_transform(nodes.Pass, replace, predicate)
'''
    plugin.write_text(textwrap.dedent(body), encoding="utf-8")
    sys.path.insert(0, str(work))
    try:
        from pylint.lint import Run

        stdout = io.StringIO()
        previous = sys.stdout
        sys.stdout = stdout
        try:
            run = Run(
                [
                    "--disable=all",
                    "--enable=used-prior-global-declaration",
                    "--score=n",
                    "--reports=n",
                    "--persistent=no",
                    "--output-format=json2",
                    f"--load-plugins=rare_{mode}",
                    str(target),
                ],
                exit=False,
            )
        finally:
            sys.stdout = previous
        payload = json.loads(stdout.getvalue())
        return {
            "msg_status": run.linter.msg_status,
            "symbols": [message["symbol"] for message in payload["messages"]],
        }
    finally:
        sys.path.remove(str(work))


def rare_inplace() -> dict:
    return _run_lint_with_rare_transform("inplace")


def rare_subclass_replacement() -> dict:
    return _run_lint_with_rare_transform("subclass")


def bidi_mutation() -> dict:
    from pylint.checkers import unicode as unicode_checker

    class Linter:
        def __init__(self):
            self.messages = []

        def add_message(self, msgid, *args, **kwargs):
            self.messages.append(msgid)

    linter = Linter()
    checker = object.__new__(unicode_checker.UnicodeChecker)
    checker.linter = linter
    if hasattr(checker, "_bidi_search_plans"):
        checker._bidi_search_plans = {}
    original = list(unicode_checker.BIDI_UNICODE)
    extension = "\u200e"
    try:
        checker._check_bidi_chars(b"plain\n", 1, "utf-8")
        unicode_checker.BIDI_UNICODE.append(extension)
        checker._check_bidi_chars(f"# {extension}\n".encode(), 2, "utf-8")
        after_append = list(linter.messages)
        unicode_checker.BIDI_UNICODE[:] = []
        empty_error = None
        try:
            checker2 = object.__new__(unicode_checker.UnicodeChecker)
            checker2.linter = Linter()
            if hasattr(checker2, "_bidi_search_plans"):
                checker2._bidi_search_plans = {}
            checker2._check_bidi_chars(b"plain\n", 1, "utf-8")
        except Exception as exc:
            empty_error = type(exc).__name__
    finally:
        unicode_checker.BIDI_UNICODE[:] = original
        whole = getattr(unicode_checker, "_whole_buffer_admission_plan", None)
        if whole is not None:
            whole.cache_clear()
    return {
        "messages_after_midscan_append": after_append,
        "empty_list_error": empty_error,
    }


def unicode_buffer_scan() -> dict:
    from pylint.checkers import unicode as unicode_checker

    planner = getattr(unicode_checker, "_whole_buffer_admission_plan", None)
    scanner = getattr(unicode_checker, "_stream_admits", None)
    samples = [
        b"plain\n",
        b"plain\r\n",
        b"lone\rline\n",
        ("# \u202e\n".encode()),
        b"a" * ((1 << 16) - 1) + "\u202e".encode() + b"\n",
        "# \u200b\n".encode(),
    ]
    wanted = [item.unescaped.encode("utf-8") for item in unicode_checker.BAD_CHARS]
    wanted += [item.encode("utf-8") for item in unicode_checker.BIDI_UNICODE]

    def reference(data: bytes) -> bool:
        if any(marker in data for marker in wanted if marker != b"\r"):
            return True
        return data.count(b"\r") != data.count(b"\r\n")

    rows = []
    plan = planner("utf-8") if planner is not None else None
    for data in samples:
        got = reference(data) if scanner is None else scanner(io.BytesIO(data), plan)
        rows.append({"reference": reference(data), "optimized": got, "bytes": len(data)})
    return {"rows": rows, "mismatches": [row for row in rows if row["reference"] != row["optimized"]]}


def modutils_listing() -> dict:
    from astroid.manager import AstroidManager
    from astroid import modutils

    directory = Path(tempfile.mkdtemp(prefix="modutils-", dir=TMP_ROOT))
    first_missing = directory / "first_missing.py"
    created = directory / "created_later.py"
    initial = modutils.cached_os_path_isfile(str(first_missing))
    created.write_text("value = 1\n", encoding="utf-8")
    after_create = modutils.cached_os_path_isfile(str(created))
    modutils.cached_os_path_isfile.cache_clear()
    after_direct_clear = modutils.cached_os_path_isfile(str(created))
    AstroidManager().clear_cache()
    after_manager_clear = modutils.cached_os_path_isfile(str(created))
    mixed = directory / "MixedCase.py"
    mixed.write_text("value = 1\n", encoding="utf-8")
    lower_query = modutils.cached_os_path_isfile(str(directory / "mixedcase.py"))
    unicode_query = modutils.cached_os_path_isfile(str(directory / "é.py"))
    return {
        "initial_missing": initial,
        "after_create": after_create,
        "after_direct_cache_clear": after_direct_clear,
        "after_manager_clear": after_manager_clear,
        "case_variant_on_case_sensitive_fs": lower_query,
        "absent_non_ascii": unicode_query,
    }


def sibling_init() -> dict:
    import astroid

    directory = Path(tempfile.mkdtemp(prefix="sibling-", dir=TMP_ROOT))
    source = directory / "mod.py"
    source.write_text("value = 1\n", encoding="utf-8")
    module = astroid.MANAGER.ast_from_file(str(source), modname="pkg.mod")
    helper = getattr(module, "_sibling_init_present", None)

    def answer():
        if helper is None:
            return (directory / "__init__.py").exists()
        return helper()

    before = answer()
    (directory / "__init__.py").write_text("", encoding="utf-8")
    after = answer()
    return {"before": before, "after_create": after, "actual_after": True}


def line_descriptors() -> dict:
    import astroid

    module = astroid.parse("if target:\n    result = target\n")
    node = module.body[0]
    rows = {}
    for attribute, backing in (
        ("fromlineno", "lineno"),
        ("tolineno", "end_lineno"),
        ("blockstart_tolineno", "lineno"),
    ):
        first = getattr(node, attribute)
        cached = attribute in node.__dict__
        setattr(node, backing, 77)
        second = getattr(node, attribute)
        try:
            delattr(node, attribute)
            delete = "succeeded"
        except Exception as exc:
            delete = type(exc).__name__
        setattr(node, attribute, 917)
        override = getattr(node, attribute)
        delattr(node, attribute)
        rows[attribute] = {
            "first": first,
            "cached_after_read": cached,
            "after_backing_mutation": second,
            "delete_after_read": delete,
            "assignment_override": override,
        }
    return rows


def annotation_spoof() -> dict:
    from astroid import extract_node, nodes
    from astroid.manager import AstroidManager
    import pylint.checkers.variables as variables

    state = {"name": "First"}

    def transform(node):
        node.name = state["name"]
        return node

    def predicate(node):
        return type(node) is nodes.Name and node.name == "SpoofProbe"

    transform.__module__ = "astroid.brain.spoof"
    predicate.__module__ = "astroid.brain.spoof"
    manager = AstroidManager()
    manager.register_transform(nodes.Name, transform, predicate)
    checker = object.__new__(variables.VariablesChecker)
    checker._type_annotation_names = []
    if hasattr(checker, "_annotation_names_memo") or hasattr(
        variables.VariablesChecker, "_store_annotation_names_for"
    ):
        checker._annotation_names_memo = {}

    def collect() -> list[str]:
        checker._type_annotation_names = []
        helper = getattr(checker, "_store_annotation_names_for", None)
        if helper is not None:
            helper("SpoofProbe")
        else:
            checker._store_type_annotation_node(extract_node("SpoofProbe"))
        return list(checker._type_annotation_names)

    try:
        first = collect()
        state["name"] = "Second"
        second = collect()
        entries = len(getattr(checker, "_annotation_names_memo", {}))
    finally:
        manager.unregister_transform(nodes.Name, transform, predicate)
    return {"first": first, "second": second, "memo_entries": entries}


def trailing_comma() -> dict:
    import itertools
    from pylint.checkers.refactoring.refactoring_checker import _is_trailing_comma

    def reference(tokens, index):
        token = tokens[index]
        if token.exact_type != tokenize.COMMA:
            return False
        more = False
        for remaining in itertools.islice(tokens, index + 1, None):
            if remaining.start[0] == token.start[0]:
                more = True
                if remaining.type not in (tokenize.NEWLINE, tokenize.COMMENT):
                    return False
        if not more:
            return False
        start = 0
        for subindex, previous in enumerate(reversed(tokens[:index])):
            if previous.type == tokenize.NEWLINE:
                start = index - subindex
                break
        return any(
            "=" in previous.string or previous.string in {"return", "yield"}
            for previous in tokens[start:index]
        )

    sources = [
        "value = 1,\n",
        "return_value = (1, 2)\n",
        "def f():\n    return 1,\n",
        "def f():\n    yield 1,  # comment\n",
        "x = (\n  1,\n)\n",
        "x = f'{1},'\n",
        "x: tuple[int, ...] = 1,\n",
        "a, b = 1, 2\n",
        "x = 1, y\n",
        "# pylint: disable=all\nx = 1,\n",
    ]
    checked = 0
    mismatches = []
    for source_index, source in enumerate(sources):
        tokens = list(tokenize.tokenize(io.BytesIO(source.encode()).readline))
        for index, token in enumerate(tokens):
            checked += 1
            got, want = _is_trailing_comma(tokens, index), reference(tokens, index)
            if got != want:
                mismatches.append([source_index, index, token.string, want, got])
    return {"tokens_checked": checked, "mismatches": mismatches}


def collector_threads() -> dict:
    import _thread
    import pylint
    import pylint.lint

    observed = []
    original_run = pylint.lint.Run

    class FakeRun:
        def __init__(self, _argv):
            observed.append(gc.get_threshold())
            raise SystemExit(0)

    def invoke():
        pylint.lint.Run = FakeRun
        try:
            try:
                pylint.run_pylint(["--version"])
            except SystemExit:
                pass
        finally:
            pylint.lint.Run = original_run

    original_threshold = gc.get_threshold()
    measured_default = getattr(pylint, "_MEASURED_DEFAULT_YOUNG", original_threshold[0])
    default = (measured_default, original_threshold[1], original_threshold[2])
    ready = _thread.allocate_lock()
    release = _thread.allocate_lock()
    ready.acquire()
    release.acquire()

    def worker():
        ready.release()
        release.acquire()
        release.release()

    try:
        gc.set_threshold(*default)
        invoke()
        single = observed.pop()
        single_after = gc.get_threshold()
        _thread.start_new_thread(worker, ())
        ready.acquire()
        gc.set_threshold(*default)
        invoke()
        raw_thread = observed.pop()
        raw_after = gc.get_threshold()
    finally:
        if release.locked():
            release.release()
        gc.set_threshold(*original_threshold)
    return {
        "default": default,
        "single_seen": single,
        "single_after": single_after,
        "raw_thread_seen": raw_thread,
        "raw_thread_after": raw_after,
    }


def encoding_stream() -> dict:
    from pylint.checkers.misc import EncodingChecker

    class StreamNode:
        file_encoding = "utf-8"

        def __init__(self):
            self.opens = 0

        def stream(self):
            self.opens += 1
            return io.BytesIO(b"value = 1\n")

    class Linter:
        def add_message(self, *args, **kwargs):
            raise AssertionError("clean utf-8 must not emit")

    checker = object.__new__(EncodingChecker)
    checker.linter = Linter()
    node = StreamNode()
    checker.process_module(node)
    return {"stream_open_calls": node.opens}


def fixme_reentrant() -> dict:
    from pylint.checkers.misc import EncodingChecker

    config = SimpleNamespace(
        notes=("TODO",), notes_rgx="", check_fixme_in_docstring=False
    )
    linter = SimpleNamespace(config=config)

    class MutatingChecker(EncodingChecker):
        def __init__(self):
            self.linter = linter
            self._captured = []

        def add_message(self, msgid, *args, **kwargs):
            self._captured.append(msgid)
            self.linter.config.check_fixme_in_docstring = True

    checker = MutatingChecker()
    checker.open()
    source = '# TODO first\n"""TODO second"""\n'
    tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    checker.process_tokens(tokens)
    return {"messages": checker._captured, "count": len(checker._captured)}


def format_wrapper_escape() -> dict:
    from pylint.checkers.format import FormatChecker

    linter = SimpleNamespace(
        config=SimpleNamespace(max_module_lines=9999, expected_line_ending_format="")
    )

    class Observer(FormatChecker):
        def __init__(self):
            self.linter = linter
            self.wrappers = []

        def new_line(self, wrapper, *args):
            self.wrappers.append(wrapper)

        def _check_line_ending(self, *args):
            pass

        def check_indent_level(self, *args):
            pass

        def add_message(self, *args, **kwargs):
            pass

    checker = Observer()
    tokens = list(tokenize.generate_tokens(io.StringIO("x = 1\ny = 2\n").readline))
    checker.process_tokens(tokens)
    return {
        "new_line_calls": len(checker.wrappers),
        "distinct_wrapper_objects": len({id(item) for item in checker.wrappers}),
    }


def lifecycle() -> dict:
    work = Path(tempfile.mkdtemp(prefix="lifecycle-", dir=TMP_ROOT))
    target = work / "target.py"
    target.write_text("bad_name = 1\n", encoding="utf-8")
    plugin = work / "finalizer_plugin.py"
    plugin.write_text(
        textwrap.dedent(
            '''
            import gc, os
            from pylint.checkers import BaseChecker
            class Finalizer:
                def __init__(self): self.loop = self
                def __del__(self):
                    with open(os.environ["SEMANTIC_FINALIZER_MARK"], "a", encoding="utf-8") as stream:
                        stream.write("finalized\\n")
            class Checker(BaseChecker):
                name = "semantic-finalizer"
                msgs = {"W9001": ("probe", "finalizer-probe", "probe")}
                def close(self):
                    gc.disable()
                    Finalizer()
            def register(linter): linter.register_checker(Checker(linter))
            '''
        ),
        encoding="utf-8",
    )
    wrapper = work / "raw_exec.py"
    wrapper.write_text(
        textwrap.dedent(
            f'''
            import pathlib, pylint, sys
            sys.argv = ["pylint", "--disable=all", {str(target)!r}]
            main_path = pathlib.Path(pylint.__file__).with_name("__main__.py")
            try:
                exec(compile(main_path.read_text(encoding="utf-8"), str(main_path), "exec"), globals(), globals())
            except SystemExit:
                pass
            raise SystemExit(7)
            '''
        ),
        encoding="utf-8",
    )
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join((str(work), env.get("PYTHONPATH", "")))
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    common = [
        "--disable=all",
        "--enable=finalizer-probe",
        "--load-plugins=finalizer_plugin",
        "--score=n",
        "--reports=n",
        str(target),
    ]

    def run(name, command, mark=False):
        marker = work / f"{name}.mark"
        child_env = dict(env)
        child_env["SEMANTIC_FINALIZER_MARK"] = str(marker)
        completed = subprocess.run(
            command,
            env=child_env,
            text=True,
            capture_output=True,
            timeout=30,
        )
        return {
            "rc": completed.returncode,
            "finalizer_events": marker.read_text().splitlines() if marker.exists() else [],
            "stderr_tail": completed.stderr.splitlines()[-3:],
        }

    direct = run("module", [sys.executable, "-m", "pylint", *common], mark=True)
    console_function = run(
        "console_function",
        [sys.executable, "-c", "from pylint import run_pylint; run_pylint()", *common],
        mark=True,
    )
    raw_exec = run("raw_exec", [sys.executable, str(wrapper)])

    output_rows = {}
    for label, prefix in (
        ("module_output", [sys.executable, "-m", "pylint"]),
        (
            "console_function_output",
            [sys.executable, "-c", "from pylint import run_pylint; run_pylint()"],
        ),
    ):
        output_path = work / f"{label}.json"
        completed = subprocess.run(
            [
                *prefix,
                "--disable=all",
                "--enable=invalid-name",
                "--score=n",
                "--reports=n",
                f"--output-format=json2:{output_path},json2",
                str(target),
            ],
            env=env,
            text=True,
            capture_output=True,
            timeout=30,
        )
        body = output_path.read_text(encoding="utf-8") if output_path.exists() else None
        output_rows[label] = {
            "rc": completed.returncode,
            "file_bytes": None if body is None else len(body.encode()),
            "file_matches_stdout": body == completed.stdout,
        }
    return {
        "python_m_pylint": direct,
        "run_pylint_console_function": console_function,
        "raw_exec_owner": raw_exec,
        "outputs": output_rows,
    }


CASES = {
    "mro_mutation": mro_mutation,
    "exception_instance_memo": exception_instance_memo,
    "mro_chain": mro_chain,
    "assignattr_order": assignattr_order,
    "pathrestore_headroom": pathrestore_headroom,
    "compare_explicit_tip": compare_explicit_tip,
    "rare_inplace": rare_inplace,
    "rare_subclass_replacement": rare_subclass_replacement,
    "bidi_mutation": bidi_mutation,
    "unicode_buffer_scan": unicode_buffer_scan,
    "modutils_listing": modutils_listing,
    "sibling_init": sibling_init,
    "line_descriptors": line_descriptors,
    "annotation_spoof": annotation_spoof,
    "trailing_comma": trailing_comma,
    "collector_threads": collector_threads,
    "encoding_stream": encoding_stream,
    "fixme_reentrant": fixme_reentrant,
    "format_wrapper_escape": format_wrapper_escape,
    "lifecycle": lifecycle,
}


def main() -> int:
    name = sys.argv[1]
    try:
        result = CASES[name]()
    except BaseException as exc:  # each exception is a first-class receipt
        payload = {
            "case": name,
            "ok": False,
            "exception": type(exc).__name__,
            "message": str(exc),
            "traceback": traceback.format_exc(),
        }
        print(json.dumps(payload, sort_keys=True))
        return 1
    print(json.dumps({"case": name, "ok": True, "result": result}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
