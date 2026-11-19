"""Structural and execution-based DAX comparison utilities."""

import re

import pandas as pd


def normalize_dax(dax: str) -> str:
    if not dax:
        return ""
    tokens = re.findall(r'"(?:""|[^"])*"|\'(?:\'\'|[^\'])*\'|\[(?:\]\]|[^\]])*\]|\w+|[^\s]', dax)
    return " ".join(token if token.startswith('"') else token.upper() for token in tokens)


def structural_match(generated: str, reference: str) -> tuple[bool, str]:
    gen_norm = normalize_dax(generated)
    ref_norm = normalize_dax(reference)

    if not gen_norm:
        return False, "Empty DAX generated"

    if gen_norm == ref_norm:
        return True, "Exact match"

    alias = re.match(r"^(?!VAR\b)(?:\[[^\]]+\]|[A-Za-z_][\w ]*)\s*=\s*", generated, re.IGNORECASE)
    if alias:
        after_eq = generated[alias.end() :]
        if normalize_dax(after_eq) == ref_norm:
            return True, "Match (after stripping measure alias)"

    return False, "Structural mismatch"


def wrap_dax_for_evaluation(
    dax: str,
    expected_type: str,
    filters: list[str] | None = None,
) -> str:
    dax_clean = dax.strip()
    filters = [f.strip() for f in (filters or []) if f and f.strip()]
    if expected_type == "scalar":
        if filters:
            return f'EVALUATE ROW("Value", CALCULATE({dax_clean}, {", ".join(filters)}))'
        return f'EVALUATE ROW("Value", {dax_clean})'
    else:
        wrapper = "CALCULATETABLE" if filters else None
        if dax_clean.upper().startswith("EVALUATE"):
            inner = dax_clean[len("EVALUATE") :].strip()
            if wrapper:
                return f"EVALUATE {wrapper}({inner}, {', '.join(filters)})"
            return dax_clean
        if wrapper:
            return f"EVALUATE {wrapper}({dax_clean}, {', '.join(filters)})"
        return f"EVALUATE {dax_clean}"


def _normalize_df(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    try:
        df = df.sort_values(by=list(df.columns)).reset_index(drop=True)
    except Exception:
        df = df.reset_index(drop=True)
    return df


def execution_match(
    connector,
    generated_dax: str,
    reference_dax: str,
    expected_type: str,
    contexts: list[dict] | None = None,
) -> tuple[bool, str]:
    contexts = contexts or [{"name": "unfiltered", "filters": []}]
    details = []

    for ctx in contexts:
        name = ctx.get("name", "context")
        filters = ctx.get("filters", [])
        gen_query = wrap_dax_for_evaluation(generated_dax, expected_type, filters=filters)
        ref_query = wrap_dax_for_evaluation(reference_dax, expected_type, filters=filters)

        try:
            ref_df = connector.execute_dax(ref_query)
        except Exception as e:
            raise ReferenceEvaluationError(f"Reference DAX execution error in {name}: {e}") from e

        try:
            gen_df = connector.execute_dax(gen_query)
        except Exception as e:
            return False, f"Generated DAX execution error in {name}: {e}"

        passed, reason = compare_results(ref_df, gen_df, expected_type)

        details.append(f"{name}: {reason}")
        if not passed:
            return False, f"{name}: {reason}"

    if len(details) == 1:
        return True, details[0].split(": ", 1)[1]
    return True, f"Execution match across {len(details)} contexts"


def _compare_scalar(ref_df: pd.DataFrame, gen_df: pd.DataFrame) -> tuple[bool, str]:
    if ref_df.shape != (1, 1) or gen_df.shape != (1, 1):
        return False, "Execution mismatch: expected one scalar cell"
    return _compare_value(ref_df.iloc[0, 0], gen_df.iloc[0, 0])


def _compare_value(ref_val, gen_val) -> tuple[bool, str]:
    ref_blank = bool(pd.isna(ref_val))
    gen_blank = bool(pd.isna(gen_val))
    if ref_blank and gen_blank:
        return True, "Execution match (both BLANK)"
    if ref_blank != gen_blank:
        return False, "Execution mismatch: BLANK vs value"
    ref_num = pd.to_numeric(ref_val, errors="coerce")
    gen_num = pd.to_numeric(gen_val, errors="coerce")
    if not pd.isna(ref_num) and not pd.isna(gen_num):
        if ref_num == gen_num or abs(ref_num - gen_num) < 0.01:
            return True, "Execution match (numeric)"
        return False, f"Execution mismatch: ref={ref_val}, gen={gen_val}"
    if str(ref_val) == str(gen_val):
        return True, "Execution match (string)"
    return False, f"Execution mismatch: ref={ref_val}, gen={gen_val}"


TABLE_COLUMN_COMPARISON = "dax_name_casefold_v1"


def _column_name(column: str) -> str:
    match = re.fullmatch(r"(?:'(?:[^']|'')*'|[^'\[\]]+)?\[((?:\]\]|[^\]])+)\]", column)
    return (match[1].replace("]]", "]") if match else column).casefold()


def _compare_table(ref_df: pd.DataFrame, gen_df: pd.DataFrame) -> tuple[bool, str]:
    ref_df = ref_df.rename(columns=_column_name)
    gen_df = gen_df.rename(columns=_column_name)
    if ref_df.shape != gen_df.shape:
        return False, f"Execution mismatch: ref={ref_df.shape}, gen={gen_df.shape}"
    if not ref_df.columns.is_unique or not gen_df.columns.is_unique:
        return False, "Execution mismatch: ambiguous table column names"
    if set(ref_df.columns) != set(gen_df.columns):
        missing = sorted(set(ref_df.columns) - set(gen_df.columns))
        extra = sorted(set(gen_df.columns) - set(ref_df.columns))
        return False, f"Execution mismatch: table columns missing={missing}, extra={extra}"
    aligned = gen_df[list(ref_df.columns)].copy()
    for column in ref_df.columns:
        if pd.api.types.is_numeric_dtype(ref_df[column]):
            try:
                aligned[column] = pd.to_numeric(aligned[column], errors="raise")
            except (ValueError, TypeError):
                pass
    ref_norm = _normalize_df(ref_df)
    gen_norm = _normalize_df(aligned)
    for ref_row, gen_row in zip(
        ref_norm.itertuples(index=False, name=None),
        gen_norm.itertuples(index=False, name=None),
    ):
        for column, ref_val, gen_val in zip(ref_norm.columns, ref_row, gen_row):
            if isinstance(ref_val, str):
                if not isinstance(gen_val, str) or ref_val != gen_val:
                    return False, f"Execution mismatch: table text value in {column}"
                continue
            passed, reason = _compare_value(ref_val, gen_val)
            if not passed:
                return False, reason
    return True, "Execution match (table)"


class ReferenceEvaluationError(RuntimeError):
    pass


def compare_results(ref_df: pd.DataFrame, gen_df: pd.DataFrame, expected_type: str):
    if expected_type == "scalar":
        if ref_df.shape != (1, 1):
            raise ReferenceEvaluationError(
                "Reference returned no scalar row or invalid scalar shape"
            )
        return _compare_scalar(ref_df, gen_df)
    if expected_type != "table":
        raise ValueError(f"Unknown expected type: {expected_type}")
    if not len(ref_df.columns):
        raise ReferenceEvaluationError("Reference returned no table columns")
    return _compare_table(ref_df, gen_df)


_DAX_FUNCTIONS = frozenset(
    {
        "CALCULATE",
        "SUM",
        "SUMX",
        "AVERAGE",
        "AVERAGEX",
        "COUNTROWS",
        "DISTINCTCOUNT",
        "RANKX",
        "TOPN",
        "DIVIDE",
        "DATEADD",
        "PREVIOUSMONTH",
        "SAMEPERIODLASTYEAR",
        "SWITCH",
        "IF",
        "SELECTEDVALUE",
        "KEEPFILTERS",
        "ALLSELECTED",
        "REMOVEFILTERS",
        "CONCATENATEX",
        "FILTER",
        "MAX",
        "MAXX",
        "MIN",
        "MINX",
        "COALESCE",
        "FORMAT",
        "EOMONTH",
        "LASTDATE",
        "ISBLANK",
        "ISFILTERED",
        "ADDCOLUMNS",
        "SUMMARIZE",
        "ROW",
        "NOT",
        "ABS",
        "BLANK",
    }
)


def _extract_dax_functions(dax: str) -> set[str]:
    import re

    tokens = set(re.findall(r"[A-Za-z_]\w*", dax.upper()))
    return tokens & _DAX_FUNCTIONS


def tiered_evaluate(
    connector,
    generated_dax: str,
    reference_dax: str,
    expected_type: str,
) -> dict:
    result = {
        "syntax_score": 0.0,
        "logic_score": 0.0,
        "execution_score": 0.0,
        "passed": False,
        "tier": "none",
        "reason": "",
    }

    gen_query = wrap_dax_for_evaluation(generated_dax, expected_type)
    try:
        connector.execute_dax(gen_query)
        result["syntax_score"] = 0.25
    except Exception as e:
        result["reason"] = f"Syntax error: {e}"
        return result

    ref_funcs = _extract_dax_functions(reference_dax)
    gen_funcs = _extract_dax_functions(generated_dax)
    if ref_funcs and ref_funcs & gen_funcs:
        result["logic_score"] = 0.50
        result["tier"] = "logic"

    if not ref_funcs:
        result["logic_score"] = 0.50
        result["tier"] = "logic"

    exec_ok, exec_reason = execution_match(connector, generated_dax, reference_dax, expected_type)
    if exec_ok:
        result["execution_score"] = 1.00
        result["passed"] = True
        result["tier"] = "execution"
        result["reason"] = exec_reason
        return result

    if result["tier"] != "logic":
        result["tier"] = "syntax"
    result["reason"] = exec_reason
    return result
