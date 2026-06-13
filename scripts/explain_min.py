from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.result_explainer import explain_results
import pandas as pd

df = pd.DataFrame([{'id':1,'name':'Alice','department':'Engineering','salary':120000},
                   {'id':2,'name':'Bob','department':'Engineering','salary':95000}])
ex = explain_results('Show two employees','SELECT id,name,department,salary FROM employees LIMIT 2;', df)
print('Explanation repr:', repr(ex))
print('Type:', type(ex), 'Len:', len(ex) if ex else 0)
print('\n--- Explanation ---\n', ex)
