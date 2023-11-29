from datetime import datetime, timezone
import re
from timecalc.errors import TimeCalcError

def parse_iso(ts_str: str) -> datetime:
    ts_str = ts_str.strip()
    
    # 1. Normalize fractional seconds (truncate to 6 digits, Python microsecond limit)
    match = re.search(r'\.(\d+)', ts_str)
    if match:
        frac = match.group(1)
        if len(frac) > 6:
            ts_str = ts_str.replace("." + frac, "." + frac[:6])
            
    # 2. Normalize timezone offsets:
    # If ends with Z, replace with +00:00
    if ts_str.endswith("Z"):
        ts_str = ts_str[:-1] + "+00:00"
    # If ends with [+-]HH, append :00
    elif re.search(r'[+-]\d{2}$', ts_str):
        ts_str += ":00"
    # If ends with [+-]HHMM, insert :
    else:
        m = re.search(r'([+-]\d{2})(\d{2})$', ts_str)
        if m:
            ts_str = ts_str[:-4] + m.group(1) + ":" + m.group(2)
            
    try:
        dt = datetime.fromisoformat(ts_str)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except Exception as e:
        raise TimeCalcError(f"Invalid ISO 8601 timestamp: {e}")
