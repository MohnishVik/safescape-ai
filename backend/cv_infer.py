import os
def infer_from_file(filepath):
    name = os.path.basename(filepath).lower()
    hazards = []
    if 'fade' in name or 'mark' in name: hazards.append('faded_marking')
    if 'pothole' in name: hazards.append('pothole')
    if 'school' in name: hazards.append('pedestrian')
    return {'hazards':hazards,'context':None,'confidence':0.8}
