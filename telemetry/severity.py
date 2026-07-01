def determine_alert_severity(wbgt, heat_index):
    wbgt = wbgt or 0.0
    heat_index = heat_index or 0.0
    if wbgt >= 31.0 or heat_index >= 51.0: return 'extreme', 'CRITICAL: Severe heat stress boundary breached.'
    if wbgt >= 29.0 or heat_index >= 39.0: return 'danger', 'WARNING: High thermal comfort load detected.'
    if wbgt >= 27.0 or heat_index >= 32.0: return 'warning', 'CAUTION: Thermal indices elevated.'
    return 'info', 'Nominal conditions registered across telemetry loops.'