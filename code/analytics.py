# analytics.py
import time, json, os
class Analytics:
    def __init__(self):
        self.person_timers = {}  # id -> first_seen_ts
        self.counts = {'Standing':0,'Sitting':0,'Bent':0,'Lying':0}
        self.history = []  # events
    def update(self, persons, ts):
        # naive: count statuses in current frame
        self.counts = {'Standing':0,'Sitting':0,'Bent':0,'Lying':0}
        for p in persons:
            st = p.get('status','Unknown')
            if st in self.counts:
                self.counts[st] += 1
        # record snapshot
        self.history.append({'ts':ts,'counts':self.counts.copy()})
    def save_stats(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path,'w',encoding='utf-8') as f:
            json.dump({'history':self.history}, f, ensure_ascii=False, indent=2)
