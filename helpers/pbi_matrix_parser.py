import pandas as pd

def parse_pbi_matrix(data):
    try:
        ds = data["results"][0]["result"]["data"]["dsr"]["DS"][0]

    except Exception:
        return pd.DataFrame()

    if "ValueDicts" not in ds:
        return pd.DataFrame()

    dict_key = next(iter(ds["ValueDicts"]))
    col_labels = ds["ValueDicts"][dict_key]
    num_cols = len(col_labels)

    rows = []

    last_value = None

    ph = ds.get("PH", [{}])[0].get("DM0", [])

    for row_block in ph:
        ano = row_block.get("G0")
        if ano is None:
            continue

        current_row = {lbl: None for lbl in col_labels}
        seq_col = 0

        for cell in row_block.get("X", []):
            if not cell:
                continue

            if "I" in cell:
                col_idx = cell["I"]
                seq_col = col_idx + 1
            else:
                col_idx = seq_col
                seq_col += 1

            if not (0 <= col_idx < num_cols):
                continue

            if "M0" in cell:
                val = cell["M0"]
                last_value = val

            elif "R" in cell:
                val = last_value

            else:
                continue

            current_row[col_labels[col_idx]] = val

        rows.append({"Ano": ano, **current_row})

    if not rows:
        return pd.DataFrame()

    df = pd.DataFrame(rows)

    cols = ["Ano"] + [c for c in df.columns if c != "Ano"]
    df = df[cols]

    df = df.where(pd.notnull(df), "")

    return df