# ============================================================
# CELL 43K.8F - VERIFIED TRADING HALT ACCOUNTING AND REPLAY
# STOCK V4 EXTENDED RESEARCH | broker execution DISABLED
# ============================================================
import ast
import hashlib
import json
import marshal
import time
import types
import inspect
import textwrap
import __future__
from pathlib import Path
import numpy as np
import pandas as pd

# Exact prior engine source, supplied in the original 43K.8B cell.
# It is compiled for identity validation before the separate clone is built.
BASE_ENGINE_SOURCE43K8F = 'def simulate43K8B(\n\n    data,\n\n    targets,\n\n    frequency=10,\n\n    initial_cash=5000.0,\n\n    fee_rate=.0001,\n\n    slip_rate=.0005,\n\n    missing_terminal_policy="STRICT",\n\n    distribution_settlement_lag=None,\n\n    terminal_settlement_lag=None,\n\n    schedule_offset=0\n):\n\n    dates = pd.DatetimeIndex(\n        data["dates"]\n    )\n\n    assets = pd.Index(\n        data["assets"]\n    )\n\n    targets = np.asarray(\n        targets,\n        dtype=np.float64\n    )\n\n    n_dates = len(dates)\n    n_assets = len(assets)\n\n    assert targets.shape == (\n        n_dates,\n        n_assets\n    )\n\n    assert n_dates > 0\n    assert frequency >= 1\n    assert initial_cash > 0\n\n    assert 0 <= fee_rate < .10\n    assert 0 <= slip_rate < .10\n\n    assert np.isfinite(targets).all()\n    assert (targets >= 0).all()\n\n    assert (\n        targets.sum(axis=1)\n        <= 1.0 + 1e-9\n    ).all()\n\n    for lag in [\n\n        distribution_settlement_lag,\n\n        terminal_settlement_lag\n\n    ]:\n\n        assert (\n\n            lag is None\n\n            or\n\n            (\n                isinstance(lag, int)\n                and lag >= 1\n            )\n        )\n\n    missing_terminal_scenarios = {\n\n        "STRICT":\n            None,\n\n        "ZERO_RECOVERY":\n            -1.0,\n\n        "PARTIAL_30":\n            -.30,\n\n        "FULL_RECOVERY":\n            0.0\n    }\n\n    assert missing_terminal_policy in (\n        missing_terminal_scenarios\n    )\n\n    cash = float(initial_cash)\n\n    holdings = np.zeros(\n        n_assets,\n        dtype=float\n    )\n\n    last_mark_date = np.full(\n\n        n_assets,\n\n        np.datetime64("NaT"),\n\n        dtype="datetime64[ns]"\n    )\n\n    last_raw_close = np.full(\n\n        n_assets,\n\n        np.nan\n    )\n\n    permanently_terminal = np.zeros(\n\n        n_assets,\n\n        dtype=bool\n    )\n\n    receivables = []\n\n    rows = []\n\n    previous_equity = float(\n        initial_cash\n    )\n\n    def receivable_value(kind=None):\n\n        return float(sum(\n\n            item["amount"]\n\n            for item in receivables\n\n            if kind is None\n            or item["kind"] == kind\n        ))\n\n    def add_receivable(\n        index,\n        amount,\n        kind,\n        lag\n    ):\n\n        assert np.isfinite(amount)\n\n        if abs(amount) <= 1e-12:\n            return\n\n        due = (\n\n            None\n\n            if lag is None\n\n            else index + lag\n        )\n\n        receivables.append({\n\n            "amount":\n                float(amount),\n\n            "kind":\n                kind,\n\n            "due":\n                due\n        })\n\n    # ========================================================\n    # DAILY PORTFOLIO SIMULATION\n    # ========================================================\n\n    for i, date in enumerate(dates):\n\n        open_prices = data["open"][i]\n\n        close_prices = data["close"][i]\n\n        overnight = data["overnight"][i]\n\n        intraday = data["intraday"][i]\n\n        distributions = data[\n            "distribution"\n        ][i]\n\n        previous_membership = data[\n            "member_previous"\n        ][i].astype(bool)\n\n        # ----------------------------------------------------\n        # A. Settle only previously recognized receivables.\n        # ----------------------------------------------------\n\n        unsettled = []\n        settlement_today = 0.0\n\n        for item in receivables:\n\n            if (\n\n                item["due"] is not None\n\n                and\n\n                item["due"] <= i\n            ):\n\n                settlement_today += item[\n                    "amount"\n                ]\n\n            else:\n\n                unsettled.append(item)\n\n        receivables = unsettled\n\n        cash += settlement_today\n\n        assert cash >= -1e-7\n\n        prior_holdings = holdings.copy()\n\n        prior_held = prior_holdings > 1e-10\n\n        valid_open = (\n\n            np.isfinite(open_prices)\n\n            &\n\n            (open_prices > 0)\n        )\n\n        valid_close = (\n\n            np.isfinite(close_prices)\n\n            &\n\n            (close_prices > 0)\n        )\n\n        opening_held = (\n\n            prior_held\n\n            & valid_open\n        )\n\n        # ----------------------------------------------------\n        # B. Apply ordinary overnight movement.\n        # ----------------------------------------------------\n\n        invalid_overnight = (\n\n            opening_held\n\n            &\n\n            (\n\n                ~np.isfinite(overnight)\n\n                |\n\n                (overnight <= 0)\n            )\n        )\n\n        if invalid_overnight.any():\n\n            affected = assets[\n                invalid_overnight\n            ].tolist()\n\n            raise UnresolvedAccounting43K8B(\n\n                f"{date.date()} | "\n\n                f"Unresolved overnight valuation | "\n\n                f"{affected}"\n            )\n\n        holdings[opening_held] *= (\n            overnight[opening_held]\n        )\n\n        overnight_pnl = float(\n\n            holdings.sum()\n\n            - prior_holdings.sum()\n        )\n\n        opening_equity = (\n\n            cash\n\n            + holdings.sum()\n\n            + receivable_value()\n        )\n\n        assert np.isclose(\n\n            opening_equity,\n\n            previous_equity + overnight_pnl,\n\n            atol=1e-7,\n\n            rtol=1e-10\n        )\n\n        # Missing opens are not fabricated.\n        # Existing holdings with no open remain inaccessible.\n\n        blocked_holdings = (\n\n            (holdings > 1e-10)\n\n            & ~valid_open\n        )\n\n        # ----------------------------------------------------\n        # C. Determine scheduled rebalancing.\n        # ----------------------------------------------------\n\n        scheduled = (\n\n            (i + schedule_offset)\n\n            % frequency == 0\n        )\n\n        target = targets[i].copy()\n\n        assert not np.any(\n\n            (target > 1e-10)\n\n            & ~previous_membership\n        )\n\n        blocked_targets = int(\n\n            (\n\n                (target > 1e-10)\n\n                & ~valid_open\n\n            ).sum()\n\n        ) if scheduled else 0\n\n        target[~valid_open] = 0.0\n\n        # A terminated security cannot be purchased again.\n\n        target[permanently_terminal] = 0.0\n\n        forced_exit_mask = (\n\n            (holdings > 1e-10)\n\n            & ~previous_membership\n\n            & valid_open\n        )\n\n        target[forced_exit_mask] = 0.0\n\n        orders = 0\n        fees = 0.0\n        slippage = 0.0\n        traded = 0.0\n\n        # ----------------------------------------------------\n        # D. Execute using the original order engine.\n        # ----------------------------------------------------\n\n        if scheduled:\n\n            tradable_holdings = holdings.copy()\n\n            tradable_holdings[\n                blocked_holdings\n            ] = 0.0\n\n            # Dollar-valued positions represented with\n            # unit execution price. Fees and slippage\n            # remain proportional to original notional.\n\n            result = execute38(\n\n                cash,\n\n                tradable_holdings,\n\n                np.ones(\n                    n_assets,\n                    dtype=float\n                ),\n\n                target,\n\n                fee_rate,\n\n                slip_rate\n            )\n\n            cash = float(\n                result["cash"]\n            )\n\n            holdings[~blocked_holdings] = (\n\n                result["quantity"][\n                    ~blocked_holdings\n                ]\n            )\n\n            orders += int(\n                result["orders"]\n            )\n\n            fees += float(\n                result["fees"]\n            )\n\n            slippage += float(\n                result["slippage"]\n            )\n\n            traded += float(\n                result["traded"]\n            )\n\n        # ----------------------------------------------------\n        # E. Forced membership exits outside scheduled dates.\n        # ----------------------------------------------------\n\n        elif forced_exit_mask.any():\n\n            sell_reference = holdings[\n                forced_exit_mask\n            ].copy()\n\n            sell_gross = (\n\n                sell_reference\n\n                * (1 - slip_rate)\n            )\n\n            sell_fees = (\n\n                sell_gross\n\n                * fee_rate\n            )\n\n            cash += float(\n\n                (\n\n                    sell_gross\n\n                    - sell_fees\n\n                ).sum()\n            )\n\n            fees += float(\n                sell_fees.sum()\n            )\n\n            slippage += float(\n\n                (\n\n                    sell_reference\n\n                    - sell_gross\n\n                ).sum()\n            )\n\n            traded += float(\n                sell_reference.sum()\n            )\n\n            orders += int(\n                forced_exit_mask.sum()\n            )\n\n            holdings[\n                forced_exit_mask\n            ] = 0.0\n\n        post_trade_equity = (\n\n            cash\n\n            + holdings.sum()\n\n            + receivable_value()\n        )\n\n        assert np.isclose(\n\n            opening_equity - post_trade_equity,\n\n            fees + slippage,\n\n            atol=1e-7,\n\n            rtol=1e-10\n        )\n\n        assert cash >= -1e-7\n\n        assert (\n            holdings >= -1e-10\n        ).all()\n\n        # ----------------------------------------------------\n        # F. Apply ordinary intraday movement.\n        # ----------------------------------------------------\n\n        current_held = holdings > 1e-10\n\n        ordinary_held = (\n\n            current_held\n\n            & valid_open\n        )\n\n        invalid_intraday = (\n\n            ordinary_held\n\n            &\n\n            (\n\n                ~valid_close\n\n                |\n\n                ~np.isfinite(intraday)\n\n                |\n\n                (intraday <= 0)\n            )\n        )\n\n        if invalid_intraday.any():\n\n            affected = assets[\n                invalid_intraday\n            ].tolist()\n\n            raise UnresolvedAccounting43K8B(\n\n                f"{date.date()} | "\n\n                f"Unresolved intraday valuation | "\n\n                f"{affected}"\n            )\n\n        before_intraday = float(\n            holdings.sum()\n        )\n\n        holdings[ordinary_held] *= (\n            intraday[ordinary_held]\n        )\n\n        intraday_pnl = (\n\n            float(holdings.sum())\n\n            - before_intraday\n        )\n\n        # ----------------------------------------------------\n        # G. Economic distribution entitlement.\n        # ----------------------------------------------------\n\n        # Prior-close holders receive the residual.\n        # New opening buyers do not receive prior entitlement.\n\n        entitled = (\n\n            prior_held\n\n            & np.isfinite(distributions)\n        )\n\n        distribution_today = float(\n\n            np.dot(\n\n                prior_holdings[entitled],\n\n                distributions[entitled]\n            )\n        )\n\n        add_receivable(\n\n            i,\n\n            distribution_today,\n\n            "DISTRIBUTION",\n\n            distribution_settlement_lag\n        )\n\n        # ----------------------------------------------------\n        # H. Process terminal events at session close.\n        # ----------------------------------------------------\n\n        terminal_events_today = 0\n\n        terminal_recovery_today = 0.0\n\n        terminal_pnl = 0.0\n\n        missing_terminal_scenarios_used = 0\n\n        for event in data["events"].get(\n            date,\n            []\n        ):\n\n            j = event["asset"]\n\n            assert not permanently_terminal[j]\n\n            permanently_terminal[j] = True\n\n            if holdings[j] <= 1e-10:\n                continue\n\n            if valid_open[j]:\n\n                raise UnresolvedAccounting43K8B(\n\n                    f"{date.date()} | "\n\n                    "Terminal event with tradable open"\n                )\n\n            reference_date = np.datetime64(\n\n                event["reference_date"],\n\n                "ns"\n            )\n\n            # Do not invent a bridge over an unverified\n            # reference date or a missing last mark.\n\n            if (\n\n                last_mark_date[j]\n                != reference_date\n\n                or\n\n                not np.isfinite(\n                    last_raw_close[j]\n                )\n\n                or\n\n                last_raw_close[j] <= 0\n            ):\n\n                raise UnresolvedAccounting43K8B(\n\n                    f"{date.date()} | "\n\n                    f"Terminal reference requires "\n\n                    f"additional bridge | {assets[j]}"\n                )\n\n            observed_return = event[\n                "return"\n            ]\n\n            if not np.isfinite(\n                observed_return\n            ):\n\n                scenario_return = (\n\n                    missing_terminal_scenarios[\n                        missing_terminal_policy\n                    ]\n                )\n\n                if scenario_return is None:\n\n                    raise UnresolvedAccounting43K8B(\n\n                        f"{date.date()} | "\n\n                        f"Missing terminal return | "\n\n                        f"{assets[j]}"\n                    )\n\n                observed_return = (\n                    scenario_return\n                )\n\n                missing_terminal_scenarios_used += 1\n\n            assert observed_return >= -1\n\n            assert event[\n                "reference_price"\n            ] > 0\n\n            reference_value = (\n\n                holdings[j]\n\n                *\n\n                event["reference_price"]\n\n                /\n\n                last_raw_close[j]\n            )\n\n            recovery = (\n\n                reference_value\n\n                * (1 + observed_return)\n            )\n\n            assert np.isfinite(recovery)\n            assert recovery >= 0\n\n            terminal_pnl += (\n\n                recovery\n\n                - holdings[j]\n            )\n\n            holdings[j] = 0.0\n\n            add_receivable(\n\n                i,\n\n                recovery,\n\n                "TERMINAL",\n\n                terminal_settlement_lag\n            )\n\n            terminal_events_today += 1\n\n            terminal_recovery_today += recovery\n\n        # ----------------------------------------------------\n        # I. Reject unresolved positions at the close.\n        # ----------------------------------------------------\n\n        unresolved_held = (\n\n            (holdings > 1e-10)\n\n            &\n\n            (\n\n                ~valid_open\n\n                |\n\n                ~valid_close\n            )\n        )\n\n        if unresolved_held.any():\n\n            affected = assets[\n                unresolved_held\n            ].tolist()\n\n            raise UnresolvedAccounting43K8B(\n\n                f"{date.date()} | "\n\n                f"Unresolved held position | "\n\n                f"{affected}"\n            )\n\n        # Update the most recent known closing valuation.\n\n        closing_held = holdings > 1e-10\n\n        last_raw_close[closing_held] = (\n            close_prices[closing_held]\n        )\n\n        last_mark_date[closing_held] = (\n\n            np.datetime64(\n                date,\n                "ns"\n            )\n        )\n\n        # ----------------------------------------------------\n        # J. Portfolio accounting reconciliation.\n        # ----------------------------------------------------\n\n        distribution_receivable = (\n\n            receivable_value(\n                "DISTRIBUTION"\n            )\n        )\n\n        terminal_receivable = (\n\n            receivable_value(\n                "TERMINAL"\n            )\n        )\n\n        invested = float(\n            holdings.sum()\n        )\n\n        equity = (\n\n            cash\n\n            + invested\n\n            + distribution_receivable\n\n            + terminal_receivable\n        )\n\n        expected_equity = (\n\n            previous_equity\n\n            + overnight_pnl\n\n            - fees\n\n            - slippage\n\n            + intraday_pnl\n\n            + distribution_today\n\n            + terminal_pnl\n        )\n\n        assert np.isclose(\n\n            equity,\n\n            expected_equity,\n\n            atol=1e-7,\n\n            rtol=1e-10\n\n        ), (\n\n            date,\n\n            equity,\n\n            expected_equity\n        )\n\n        assert equity >= -1e-7\n\n        assert cash >= -1e-7\n\n        daily_return = (\n\n            equity / previous_equity - 1\n\n            if previous_equity > 0\n\n            else np.nan\n        )\n\n        rows.append({\n\n            "Date":\n                date,\n\n            "Equity":\n                equity,\n\n            "Cash":\n                cash,\n\n            "Invested":\n                invested,\n\n            "Distribution Receivable":\n                distribution_receivable,\n\n            "Terminal Receivable":\n                terminal_receivable,\n\n            "Total Receivables":\n                (\n                    distribution_receivable\n                    + terminal_receivable\n                ),\n\n            "Daily Return":\n                daily_return,\n\n            "Exposure":\n\n                invested / equity\n\n                if equity > 0\n\n                else np.nan,\n\n            "Positions":\n                int(closing_held.sum()),\n\n            "Orders":\n                orders,\n\n            "Fees":\n                fees,\n\n            "Slippage":\n                slippage,\n\n            "Traded Notional":\n                traded,\n\n            "Turnover":\n\n                traded / opening_equity\n\n                if opening_equity > 0\n\n                else np.nan,\n\n            "Scheduled Rebalance":\n                bool(scheduled),\n\n            "Blocked Targets":\n                blocked_targets,\n\n            "Forced Exits":\n                int(forced_exit_mask.sum()),\n\n            "Terminal Events":\n                terminal_events_today,\n\n            "Terminal Economic Recovery":\n                terminal_recovery_today,\n\n            "Distribution Economic Residual":\n                distribution_today,\n\n            "Settled Receivables":\n                settlement_today,\n\n            "Missing Terminal Scenarios Used":\n                missing_terminal_scenarios_used,\n\n            "Accounting Error":\n                equity - expected_equity\n        })\n\n        previous_equity = equity\n\n    result = pd.DataFrame(\n        rows\n    ).set_index("Date")\n\n    assert len(result) == n_dates\n\n    return result'


def engine_code_signature43K8F(code):
    # Ignore source locations only. Verify instructions, constants, symbols,
    # local variable layout, exception tables and nested function semantics.
    constants=tuple(engine_code_signature43K8F(c) if isinstance(c,types.CodeType) else c for c in code.co_consts)
    return (code.co_code,constants,code.co_names,code.co_varnames,code.co_freevars,code.co_cellvars,
            code.co_argcount,code.co_posonlyargcount,code.co_kwonlyargcount,code.co_flags,
            code.co_exceptiontable,code.co_stacksize)


def recover_engine_source43K8F(original):
    # The runtime may have been reconstructed from a later saved source.
    # Use the actual registered function and verified saved cell rather than
    # assuming the chat copy is identical. No recovery cell is executed.
    root=Path('research_output/stock_v4/runtime_checkpoints')
    folders=[root/'incremental_v2/automatic_checkpoints/20261211_044302_887450_43K.8B',
             root/'single_cell_v3/20261211_051009_671472_43K8D']
    future_mask=0
    for name in __future__.all_feature_names:
        future_mask |= getattr(__future__,name).compiler_flag
    flags=original.__code__.co_flags & future_mask
    print('Runtime strict engine filename:',original.__code__.co_filename)
    print('Runtime compiler future flags:',flags)
    reference=engine_code_signature43K8F(original.__code__)
    mismatch=[]
    fields=['instructions','constants','names','local variables','free variables','cell variables',
            'positional args','positional-only args','keyword-only args','flags','exception table','stack size']
    def verified_digests(obj,rel):
        out=set()
        def match(p):
            return isinstance(p,str) and p.replace('\\','/') in (rel,Path(rel).name)
        def digest(v):
            if isinstance(v,str) and len(v)==64 and all(c in '0123456789abcdefABCDEF' for c in v):
                out.add(v.lower())
            elif isinstance(v,dict):
                for k,t in v.items():
                    if k.lower() in ('sha256','hash','checksum','digest'): digest(t)
        if isinstance(obj,dict):
            for k,v in obj.items():
                if match(k): digest(v)
            if any(match(obj.get(k)) for k in ('path','relative_path','filename','file','name','source_path')):
                for k,v in obj.items():
                    if k.lower() in ('sha256','hash','checksum','digest'): digest(v)
            for v in obj.values(): out.update(verified_digests(v,rel))
        elif isinstance(obj,list):
            for v in obj: out.update(verified_digests(v,rel))
        return out
    def valid_source_candidates():
        # Prefer checksum-verified original source in Google Drive. The source
        # is only parsed/compiled, not run, avoiding any replay side effects.
        for folder in folders:
            if not folder.is_dir(): continue
            manifests=[]
            for p in folder.glob('*.json'):
                if 'manifest' not in p.name.lower(): continue
                try: manifests.append(json.loads(p.read_text()))
                except (OSError,ValueError): continue
            paths=(sorted(folder.rglob('*.py')) if folder==folders[0]
                   else sorted(folder.rglob('*43K.8B*input_0035.py')))
            for p in paths:
                raw=p.read_bytes(); rel=p.relative_to(folder).as_posix()
                digest=hashlib.sha256(raw).hexdigest()
                if any(digest in verified_digests(m,rel) for m in manifests):
                    source=raw.decode('utf-8')
                    if 'def simulate43K8B(' in source:
                        yield str(p),source,'SAVED_SOURCE_SHA256_VERIFIED'
        # Exact source retrieved from the already loaded runtime is acceptable
        # only if it recompiles to the same complete code signature.
        try:
            yield 'inspect.getsource(runtime)',textwrap.dedent(inspect.getsource(original)),'RUNTIME_SOURCE'
        except (OSError,TypeError): pass
        p=Path(original.__code__.co_filename)
        if p.is_file():
            try: yield str(p),p.read_text(),'RUNTIME_FILENAME'
            except (OSError,UnicodeError): pass
        try:
            history=get_ipython().user_ns.get('In',[])
            for i,source in reversed(list(enumerate(history))):
                if isinstance(source,str) and 'def simulate43K8B(' in source:
                    yield f'IPython input {i}',source,'RUNTIME_HISTORY'
        except (NameError,AttributeError): pass
        yield 'original chat source',BASE_ENGINE_SOURCE43K8F,'COPIED_SOURCE'
    seen=set()
    for label,source,provenance in valid_source_candidates():
        try: tree=ast.parse(source)
        except SyntaxError: continue
        for node in tree.body:
            if not isinstance(node,ast.FunctionDef) or node.name!='simulate43K8B': continue
            # Deduplicate equivalent ASTs; still report provenance of the first.
            key=ast.dump(node,include_attributes=False)
            if key in seen: continue
            seen.add(key)
            fn_tree=ast.Module(body=[node],type_ignores=[])
            ast.fix_missing_locations(fn_tree)
            # Reproduce IPython/restoration compiler future flags explicitly.
            # Compile the isolated function and the containing cell, if possible.
            # The code object is extracted without executing either module.
            for candidate_tree,kind in [(fn_tree,'function'),(tree,'containing cell')]:
                for compiler_flags in dict.fromkeys([flags,0]):
                    try:
                        compiled=compile(candidate_tree,'<strict-engine-source-check>','exec',flags=compiler_flags,dont_inherit=True,optimize=0)
                        code=next(c for c in compiled.co_consts if isinstance(c,types.CodeType) and c.co_name=='simulate43K8B')
                    except (SyntaxError,StopIteration,ValueError): continue
                    sig=engine_code_signature43K8F(code)
                    if sig==reference:
                        print('Strict engine source selected:',label)
                        print('Source provenance:',provenance,'| compiled as',kind)
                        print('Full code signature including assertions and exception paths: EXACT MATCH')
                        return fn_tree,compiler_flags
                    mismatch.append((label,kind,compiler_flags,[f for f,x,y in zip(fields,sig,reference) if x!=y]))
    print('Source identity mismatch diagnostics:',mismatch[:12])
    raise AssertionError('No source reproduced the original strict engine; no backtests rerun or original engine changed')


def build_halt_engine43K8F(original):
    tree,compiler_flags=recover_engine_source43K8F(original)
    node=tree.body[0]
    assert isinstance(node,ast.FunctionDef) and node.name=='simulate43K8B'
    node.name='simulate43K8F'
    node.args.args.append(ast.arg(arg='halt_policy'))
    node.args.defaults.append(ast.Constant(value=None))
    loop=next(x for x in node.body if isinstance(x,ast.For) and isinstance(x.target,ast.Tuple) and [e.id for e in x.target.elts]==['i','date'])
    # Deliberate additions to an independent clone, never the original function.
    at=node.body.index(loop)
    node.body[at:at]=ast.parse('''
if halt_policy is None:
    halt_policy = {}
halt_pending = np.zeros(n_assets, dtype=bool)
''').body
    def assignment(name):
        hits=[x for x in loop.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in x.targets)]
        assert len(hits)==1,(name,len(hits))
        return hits[0]
    def after(name,source):
        i=loop.body.index(assignment(name)); loop.body[i+1:i+1]=ast.parse(source).body
    after('opening_held','''
# Only events explicitly verified by a dated public announcement and TAQ.
# No event can make an unavailable opening price tradable.
halt_mask = np.zeros(n_assets, dtype=bool)
verified_halt = False
resume_repricing = 0.0
halt_event = halt_policy.get(date)
if halt_event is not None:
    j = int(halt_event['asset'])
    assert 0 <= j < n_assets
    assert assets[j] == halt_event['asset_identifier']
    ref_date = np.datetime64(halt_event['reference_date'], 'ns')
    reference_price = float(halt_event['reference_price'])
    assert reference_price > 0
    assert all(e['asset'] != j for e in data['events'].get(date, []))
    if halt_event['kind'] == 'HALT':
        # A pre-open announced halt is known at this session. A missing close
        # is not a trading signal; it simply prevents a fresh valuation at close.
        assert not valid_open[j] and not valid_close[j]
        assert not np.isfinite(distributions[j]) or distributions[j] == 0.0
        assert not halt_pending[j]
        halt_mask[j] = True
        verified_halt = True
        if prior_held[j]:
            assert last_mark_date[j] == ref_date
            assert np.isclose(last_raw_close[j],reference_price,rtol=0,atol=1e-9)
            halt_pending[j] = True
    elif halt_event['kind'] == 'RESUME':
        # Reprice a previously inaccessible holding only when an actual open
        # is observed. The later close is never used to price the opening order.
        assert valid_open[j]
        assert not np.isfinite(distributions[j]) or distributions[j] == 0.0
        if prior_held[j]:
            assert halt_pending[j]
            assert last_mark_date[j] == ref_date
            assert np.isclose(last_raw_close[j],reference_price,rtol=0,atol=1e-9)
            assert not np.isfinite(overnight[j]), 'Ordinary link already exists'
            overnight = overnight.copy()
            overnight[j] = open_prices[j] / last_raw_close[j]
            resume_repricing = float(prior_holdings[j]*(overnight[j]-1.0))
        else:
            assert not halt_pending[j]
        halt_pending[j] = False
    else:
        raise AssertionError('Unknown verified halt event')
''')
    # Preserve the strict missing-price rejection for all other positions.
    reject=assignment('unresolved_held')
    reject.value=ast.BinOp(left=reject.value,op=ast.BitAnd(),right=ast.UnaryOp(op=ast.Invert(),operand=ast.Name(id='halt_mask',ctx=ast.Load())))
    after('closing_held','''
assert np.array_equal(holdings[halt_mask], prior_holdings[halt_mask]), 'Halted holdings were altered'
assert not (valid_open & halt_mask).any()
markable = closing_held & ~halt_mask
stale_value = float(holdings[closing_held & halt_mask].sum())
stale_positions = int((closing_held & halt_mask).sum())
''')
    for stmt in loop.body:
        if isinstance(stmt,ast.Assign) and any(isinstance(t,ast.Subscript) and isinstance(t.value,ast.Name) and t.value.id in ('last_raw_close','last_mark_date') for t in stmt.targets):
            class ReplaceMarkable(ast.NodeTransformer):
                def visit_Name(self,n):
                    if n.id=='closing_held': return ast.copy_location(ast.Name(id='markable',ctx=n.ctx),n)
                    return n
            ReplaceMarkable().visit(stmt)
    marks=[stmt for stmt in loop.body if isinstance(stmt,ast.Assign) and any(isinstance(t,ast.Subscript) and isinstance(t.value,ast.Name) and t.value.id in ('last_raw_close','last_mark_date') for t in stmt.targets)]
    assert len(marks)==2 and all(any(isinstance(n,ast.Name) and n.id=='markable' for n in ast.walk(stmt)) for stmt in marks)
    row_append=next(stmt for stmt in loop.body if isinstance(stmt,ast.Expr) and isinstance(stmt.value,ast.Call) and isinstance(stmt.value.func,ast.Attribute) and isinstance(stmt.value.func.value,ast.Name) and stmt.value.func.value.id=='rows' and stmt.value.func.attr=='append')
    d=row_append.value.args[0]; assert isinstance(d,ast.Dict)
    for k,v in [('Verified Halt Session','verified_halt'),('Stale Halt Positions','stale_positions'),('Stale Halt Value','stale_value'),('Verified Resume Repricing PnL','resume_repricing')]:
        d.keys.append(ast.Constant(value=k)); d.values.append(ast.Name(id=v,ctx=ast.Load()))
    ast.fix_missing_locations(tree)
    compile_ns=original.__globals__
    exec(compile(tree,'<verified-halt-engine-43K8F>','exec',flags=compiler_flags,dont_inherit=True,optimize=0),compile_ns)
    clone=compile_ns['simulate43K8F']
    return clone,ast.unparse(tree)


def prefix_data43K8F(data,n):
    result={key:(value[:n].copy() if isinstance(value,np.ndarray) and value.ndim==2 else value) for key,value in data.items()}
    result['dates']=pd.DatetimeIndex(data['dates'])[:n]
    result['events']={date:events for date,events in data['events'].items() if date<=result['dates'][-1]}
    return result


def run_halt_research43K8F():
    started=time.perf_counter()
    print('STOCK V4 - VERIFIED TRADING HALT ACCOUNTING')
    print('Broker execution: DISABLED')
    assert summary43K8E['status']=='ACCOUNTING_BLOCKER_DIAGNOSTIC_COMPLETE'
    assert summary43K8E['prefix_failure_reproductions']==23
    assert len(GRID_RESULTS43K8D)==595 and len(GRID_BLOCKERS43K8D)==23 and len(TARGETS43K7B)==119
    assert len(GRID_CURVES43K8D)==572
    integrity43J5()
    assert engine_fingerprint43K8E()==engine_before43K8E
    original_hash=hashlib.sha256(marshal.dumps(simulate43K8B.__code__)).hexdigest()
    original_grid=GRID_RESULTS43K8D.copy(deep=True)
    old_blockers=GRID_BLOCKERS43K8D.copy(deep=True)
    print('Original engine and grid integrity: PASS')

    # Public contemporaneous announcement: Regeneron IR release, 7:05 AM EDT
    # on 2015-06-09, states that Nasdaq halted REGN for an FDA advisory review.
    # Independent user-run I9 evidence confirms the dated identity and zero
    # regular-session transaction records, without fabricating missing prices.
    evidence={'public_announcement_url':'https://newsroom.regeneron.com/news-releases/news-release-details/trading-regeneron-common-stock-halted-0/',
              'announcement_timestamp_et':'2015-06-09 07:05:00','source':'Regeneron contemporaneous investor relations release',
              'independent_news_url':'https://www.rttnews.com/amp/2509937/regeneron-pharmaceuticals-inc-regn-is-down-despite-fda-recommendation.aspx',
              'taq_audit_receipt':'I9_20261212_003832_180842','taq_identity_review':'dated CUSIP and official link agree for all three sessions',
              'taq_regular_session_no_records':True,'taq_raw_trade_records_three_sessions':[12301,0,20973],
              'taq_evidence_transcribed_from_user_report':True,'official_halt_confirmed_publicly':True,
              'taq_close_and_open_reference_corroboration':['2015-06-08 540.98 / 526.09','2015-06-10 505.73 / 512.32']}
    data=ENGINE_INPUTS43K8B; dates=pd.DatetimeIndex(data['dates']); assets=pd.Index(data['assets'])
    d0,h,r=map(pd.Timestamp,['2015-06-08','2015-06-09','2015-06-10'])
    i=int(dates.get_loc(h)); j=int(pd.Index(pd.to_numeric(assets)).get_loc(76614))
    assert dates[i-1]==d0 and dates[i+1]==r
    source=BLOCKER_SOURCE_WINDOW43K8E.set_index('dlycaldt').sort_index()
    source.index=pd.to_datetime(source.index)
    assert source.index.is_unique and all(d in source.index for d in [d0,h,r])
    a,b,c=source.loc[d0],source.loc[h],source.loc[r]
    assert str(b['ticker'])=='REGN' and str(b['dlyprcflg'])=='MP' and str(b['dlyretmissflg'])=='MP'
    assert str(b['tradingstatusflg'])=='A' and str(b['dlydelflg'])=='N'
    assert all(pd.isna(b[k]) for k in ['dlyopen','dlyclose','dlyprc','dlyret','dlyretx'])
    assert all(float(source.loc[d,k])==0.0 for d in [d0,h,r] for k in ['dlyorddivamt','dlynonorddivamt'])
    assert all(float(source.loc[d,k])==1.0 for d in [d0,h,r] for k in ['dlyfacprc','dlycumfacpr','dlycumfacshr'])
    assert all(str(source.loc[d,'dlydelflg'])=='N' for d in [d0,h,r])
    assert pd.Timestamp(c['dlyprevdt'])==d0 and str(c['dlyprevprcflg'])=='TR'
    assert np.isclose(float(c['dlyprevprc']),float(a['dlyclose']),rtol=0,atol=1e-9)
    last,op,cl=map(float,[a['dlyclose'],c['dlyopen'],c['dlyclose']])
    assert np.allclose([last,op,cl],[526.09,505.73,512.32],rtol=0,atol=1e-9)
    assert np.isclose(cl/last-1,float(c['dlyretx']),rtol=0,atol=5.1e-7)
    assert np.isclose(cl/last-1,float(c['dlyret']),rtol=0,atol=5.1e-7)
    assert np.isnan(data['open'][i,j]) and np.isnan(data['close'][i,j])
    assert np.isnan(data['overnight'][i+1,j])
    assert np.isclose(data['open'][i+1,j],op) and np.isclose(data['close'][i+1,j],cl)
    assert np.isclose(data['intraday'][i+1,j],cl/op,rtol=0,atol=1e-10)
    assert data['member_previous'][i,j] and data['member_previous'][i+1,j]
    assert all(not any(e['asset']==j for e in data['events'].get(d,[])) for d in [d0,h,r])
    assert BLOCKER_TRACE43K8E['Last Raw Close'].eq(last).all()
    base={'asset':j,'asset_identifier':assets[j],'reference_date':d0,'reference_price':last}
    policy={h:dict(base,kind='HALT'),r:dict(base,kind='RESUME')}
    print('\n===== VERIFIED HALT AND PRICE BRIDGE =====')
    print(json.dumps(evidence,indent=2))
    print('Last observed close:',last,'| Actual reopening price:',op,'| Reopening close:',cl)
    print('Gap return to next open %:',100*(op/last-1))
    print('Next session intraday return %:',100*(cl/op-1))
    print('Total observed return over the gap %:',100*(cl/last-1))
    print('June 9 trade prices: STILL MISSING | No orders in REGN on June 9')
    clone,clone_source=build_halt_engine43K8F(simulate43K8B)
    print('Exact original engine code comparison: PASS')
    print('Independent halt-aware engine: CONSTRUCTED')

    # Small deterministic controls: a held position is inaccessible; its stale
    # mark is carried without a fabricated trade, then repriced at the real open.
    synthetic={'dates':pd.to_datetime(['2020-01-02','2020-01-03','2020-01-06']), 'assets':pd.Index([1]),
       'open':np.array([[10.],[np.nan],[8.]]), 'close':np.array([[10.],[np.nan],[9.]]),
       'overnight':np.array([[1.],[np.nan],[np.nan]]), 'intraday':np.array([[1.],[np.nan],[1.125]]),
       'distribution':np.array([[0.],[np.nan],[np.nan]]),'member_previous':np.ones((3,1),dtype=bool),'events':{}}
    sb={'asset':0,'asset_identifier':1,'reference_date':synthetic['dates'][0],'reference_price':10.}
    sp={synthetic['dates'][1]:dict(sb,kind='HALT'),synthetic['dates'][2]:dict(sb,kind='RESUME')}
    target=np.array([[1.],[0.],[0.]])
    kwargs=dict(frequency=1,initial_cash=1000.,fee_rate=0.,slip_rate=0.)
    sc=clone(synthetic,target,halt_policy=sp,**kwargs)
    assert np.allclose(sc.Equity,[1000.,1000.,800.])
    assert np.allclose(sc['Stale Halt Value'],[0.,1000.,0.])
    assert np.allclose(sc['Verified Resume Repricing PnL'],[0.,0.,-200.])
    assert sc['Orders'].iloc[1]==0 and sc['Orders'].iloc[2]>0
    hold=clone(synthetic,np.ones((3,1)),halt_policy=sp,**kwargs)
    assert np.allclose(hold.Equity,[1000.,1000.,900.])
    pc=clone(prefix_data43K8F(synthetic,2),target[:2],halt_policy=sp,**kwargs)
    pd.testing.assert_frame_equal(pc,sc.iloc[:2])
    try:
        clone(synthetic,target,halt_policy={},**kwargs)
    except UnresolvedAccounting43K8B as ex:
        assert 'Unresolved held position' in str(ex)
    else:
        raise AssertionError('Nonverified missing-price event no longer rejected')
    ordinary=prefix_data43K8F(synthetic,1)
    original=simulate43K8B(ordinary,target[:1],**kwargs); reference=clone(ordinary,target[:1],**kwargs)
    pd.testing.assert_frame_equal(original,reference[original.columns])
    print('Synthetic accounting controls: 5/5 PASS')

    # Replay exactly the original 23 blocked configurations; 572 strict curves
    # and their original results are never overwritten or joined here.
    curves={}; records=[]; blockers=[]; controls=[]
    baseline_prefix=prefix_data43K8F(data,i)
    halt_prefix=prefix_data43K8F(data,i+1)
    resume_prefix=prefix_data43K8F(data,i+2)
    trace=BLOCKER_TRACE43K8E.set_index('Strategy')
    settings=dict(frequency=1,initial_cash=5000.,fee_rate=FEE38,slip_rate=SLIPPAGE38,
                  missing_terminal_policy='STRICT',distribution_settlement_lag=None,terminal_settlement_lag=None)
    print('\n===== ORIGINAL BLOCKED CONFIGURATION REPLAY =====',flush=True)
    for n,name in enumerate(old_blockers['Strategy'],1):
        targets=TARGETS43K7B[name]
        assert targets.index.equals(ENGINE_SIGNALS43K8B) and targets.columns.equals(assets)
        weights=targets.to_numpy(dtype=float)
        before=simulate43K8B(baseline_prefix,weights[:i],**settings)
        hp=clone(halt_prefix,weights[:i+1],halt_policy=policy,**settings)
        rp=clone(resume_prefix,weights[:i+2],halt_policy=policy,**settings)
        pd.testing.assert_frame_equal(before,hp.iloc[:i][before.columns])
        pd.testing.assert_frame_equal(hp,rp.iloc[:i+1])
        stale=float(rp.at[h,'Stale Halt Value']); prior=float(trace.at[name,'Prior Holding'])
        pnl=float(rp.at[r,'Verified Resume Repricing PnL'])
        assert rp.at[h,'Stale Halt Positions']==1 and np.isclose(stale,prior,rtol=0,atol=1e-7)
        assert np.isclose(pnl,prior*(op/last-1),rtol=0,atol=1e-7)
        assert rp.at[r,'Stale Halt Positions']==0 and rp.at[r,'Stale Halt Value']==0.
        controls.append({'Strategy':name,'strict_prefix_exact':True,'halt_prefix_exact':True,'stale_value':stale,'resume_repricing_pnl':pnl,'gap_reconciled':True})
        try:
            curve=clone(data,weights,halt_policy=policy,**settings)
        except UnresolvedAccounting43K8B as ex:
            msg=str(ex)
            assert msg!=str(old_blockers.loc[old_blockers.Strategy.eq(name),'Exception'].iloc[0]), 'Original halt blocker still occurs'
            blockers.append({'Strategy':name,'Frequency':1,'Exception':msg})
            print(f'[{n}/23] {name}: SECONDARY BLOCKER | {msg}',flush=True)
        else:
            pd.testing.assert_frame_equal(rp,curve.iloc[:i+2])
            assert len(curve)==2766 and curve.index.equals(dates)
            assert curve['Stale Halt Positions'].sum()==1 and np.isfinite(curve.Equity).all()
            assert curve['Accounting Error'].abs().max()<1e-5
            curves[(name,1)]=curve
            records.append({'Strategy':name,'Frequency':1,'Status':'COMPLETED_HALT_AWARE','Final Equity':float(curve.Equity.iloc[-1]),
                            'Stale Valuation Sessions':int(curve['Stale Halt Positions'].gt(0).sum()),
                            'Maximum Accounting Error':float(curve['Accounting Error'].abs().max())})
            print(f'[{n}/23] {name}: COMPLETE',flush=True)
    assert len(controls)==23 and len(curves)+len(blockers)==23
    pd.testing.assert_frame_equal(GRID_RESULTS43K8D,original_grid)
    pd.testing.assert_frame_equal(GRID_BLOCKERS43K8D,old_blockers)
    assert len(GRID_CURVES43K8D)==572
    assert engine_fingerprint43K8E()==engine_before43K8E
    assert hashlib.sha256(marshal.dumps(simulate43K8B.__code__)).hexdigest()==original_hash
    integrity43J5()
    summary={'status':'HALT_AWARE_REPLAY_COMPLETE','verified_halt_events':1,'original_strict_grid_completed_preserved':572,
             'original_strict_grid_blocked_preserved':23,'blocked_configurations_replayed':23,'historical_prefix_controls_passed':len(controls),
             'original_halt_blocker_resolved':23,'new_complete_halt_aware_configurations':len(curves),'secondary_blocked_configurations':len(blockers),
             'total_available_completed_configurations':572+len(curves),'synthetic_controls_passed':5,
             'stale_mark_is_indicative_not_observed_trade_price':True,'halted_positions_nonspendable':True,'missing_trade_prices_imputed':False,
             'raw_crsp_modified':False,'original_engine_modified':False,'original_grid_modified':False,'future_trade_information_used':False,
             'raw_wrds_data_copied_to_drive':False,'security_level_evidence_copied_to_drive':False,'production_approved':False,
             'broker_execution':False,'next_research_stage':'43K.8G','elapsed_seconds':round(time.perf_counter()-started,2)}
    result=pd.DataFrame(records,columns=['Strategy','Frequency','Status','Final Equity','Stale Valuation Sessions','Maximum Accounting Error'])
    blocked=pd.DataFrame(blockers,columns=['Strategy','Frequency','Exception'])
    print('\n===== FINAL CELL 43K.8F SUMMARY =====')
    print(json.dumps(summary,indent=2)); print('\nSecondary blockers:'); print(blocked.to_string(index=False))
    print('Original strict grid preserved: PASS')
    print('Broker orders submitted: 0')
    return policy,evidence,clone_source,curves,result,blocked,pd.DataFrame(controls),summary


(HALT_POLICY43K8F,HALT_EVIDENCE43K8F,HALT_ENGINE_SOURCE43K8F,HALT_CURVES43K8F,HALT_RESULTS43K8F,
 HALT_BLOCKERS43K8F,HALT_CONTROLS43K8F,summary43K8F)=run_halt_research43K8F()
print('Automatic checkpoint: AWAITING POST-EXECUTION')
print('Next research stage: 43K.8G')
print('CELL 43K.8F: COMPLETE')
