# logger.py
import json, time
class EventLogger:
    def __init__(self, path='events_log.json'):
        self.path = path
        self.f = open(self.path, 'a', encoding='utf-8')
    def log(self, event, person='Unknown', details=None):
        entry = {
            'timestamp': time.strftime('%Y-%m-%dT%H:%M:%S'),
            'event': event,
            'person': person,
            'details': details
        }
        self.f.write(json.dumps(entry, ensure_ascii=False) + '\n')
        self.f.flush()
    def close(self):
        self.f.close()
