import json
from datetime import datetime,timezone
from config import OUTPUT_DIR
def record(kind,details,output):
 p=OUTPUT_DIR/(datetime.now().strftime("job_%Y%m%d_%H%M%S_%f")+".json")
 p.write_text(json.dumps({"at":datetime.now(timezone.utc).isoformat(),"kind":kind,"details":details,"output":output},indent=2))
 return str(p)
