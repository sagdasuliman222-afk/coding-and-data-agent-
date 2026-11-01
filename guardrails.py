
#Guardrail
MAX_ROWS = 100
MAX_COLUMNS = 10  
def _load_frame(filename: str) -> pd.DataFrame:
    path = resolve_input(filename)
    if path.suffix.lower() == ".xlsx":
        df = pd.read_xlsx(path, nrows=MAX_ROWS + 1)
    else:
        df = pd.read_excel(path, nrows=MAX_ROWS + 1, engine="openpyxl")
    if len(df) > MAX_ROWS:
        raise ValueError(f"Input exceeds the {MAX_ROWS} row limit.")
    if len(df.columns) > MAX_COLUMNS:
        raise ValueError(f"Input exceeds the {MAX_COLUMNS} column limit.")
    # Avoid exposing full row-level data in the model context.
    return df

@function_tool
#تفحص الملف  وترجع معلومات حوله 
def inspect_data_file(filename: str) -> str:#الدالة ترع نصوص فقط
    """Inspect an approved CSV/XLSX file and return its shape, columns, dtypes, and missing counts."""
    df = _load_frame(filename)
    result = {
        "rows": int(len(df)),
        "columns_count": int(len(df.columns)),
        "columns": [str(c) for c in df.columns],
        "dtypes": {str(k): str(v) for k, v in df.dtypes.items()},
        "missing_values": {str(k): int(v) for k, v in df.isna().sum().items()},
    }
    #جمع معلومات كاملة عن الملف وعدد الصفوف والاعمدة والبيانات المفقودة و عدد الصفوف  ويعيد اسماء الاعمة
    return json.dumps(result, ensure_ascii=False)#تحويل الناتج الى جيسون 

@function_tool
def summarize_data_file(filename: str) -> str:
    """Compute deterministic descriptive statistics for numeric columns in an approved file."""
    df = _load_frame(filename)
    numeric = df.select_dtypes(include="number")
    summary = {
        "rows": int(len(df)),
        "columns": [str(c) for c in df.columns],
        "numeric_summary": json.loads(numeric.describe().round(4).to_json()),
        "missing_values": {str(k): int(v) for k, v in df.isna().sum().items()},
    }
    #statistics for numeric columns in an approved file. It computes descriptive statistics for numeric columns in the DataFrame, including count, mean, standard deviation, minimum, maximum, and quartiles. The summary is returned as a JSON string.
    return json.dumps(summary, ensure_ascii=False)

