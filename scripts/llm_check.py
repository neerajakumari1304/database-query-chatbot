from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.sql_generator import get_llm

llm = get_llm()
print('LLM object type:', type(llm))
try:
    out = llm.predict('Say hello')
    print('Predict output repr:', repr(out))
    print('Length:', len(out) if out is not None else None)
except Exception as e:
    print('Predict raised:', e)
