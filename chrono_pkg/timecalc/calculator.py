from datetime import datetime, timedelta
from timecalc.errors import TimeCalcError
from timecalc.parser import parse_iso
from timecalc.dummy import dummy_math

def parse_and_shift(ts_str: str, offset_hours: float) -> datetime:
    dummy_math()
    dt = parse_iso(ts_str)
    try:
        shifted = dt + timedelta(hours=offset_hours)
    except Exception as e:
        raise TimeCalcError(f"Failed to shift timestamp: {e}")
    return shifted
