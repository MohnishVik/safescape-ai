import re
def normalize_issue(text, image_hint=None):
    lower = text.lower()
    norm = {}
    if 'highway' in lower or 'nh' in lower:
        norm['road_type'] = 'highway'
    elif 'city' in lower or 'urban' in lower:
        norm['road_type'] = 'urban'
    else:
        norm['road_type'] = 'rural'
    if 'curve' in lower or 'bend' in lower:
        norm['geometry'] = 'curve'
    elif 'junction' in lower or 'intersection' in lower:
        norm['geometry'] = 'junction'
    else:
        norm['geometry'] = 'straight'
    m_speed = re.search(r'(\d{2,3})\s?km', lower)
    norm['design_speed_kmph'] = int(m_speed.group(1)) if m_speed else None
    m_aadt = re.search(r'aadt\s?(\d+)', lower)
    norm['AADT'] = int(m_aadt.group(1)) if m_aadt else None
    m = re.search(r'(\d+) crash', lower)
    norm['crashes_last_year'] = int(m.group(1)) if m else 0
    norm['lighting'] = 'no' if 'no light' in lower or 'no lighting' in lower or 'night' in lower else 'yes'
    vru = []
    if 'pedestrian' in lower or 'school' in lower:
        vru.append('pedestrian')
    if 'cycle' in lower or 'bicycle' in lower:
        vru.append('cyclist')
    norm['vru_types'] = vru
    m_sh = re.search(r'shoulder\s?(\d+\.?\d*)', lower)
    norm['shoulder_width_m'] = float(m_sh.group(1)) if m_sh else None
    norm['pavement_condition'] = 'poor' if 'pothole' in lower else None
    norm['notes'] = ''
    norm['image_hints'] = image_hint or {}
    return norm
