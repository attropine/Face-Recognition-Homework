# Heimdall - main entrypoint
# Usage: python main.py --source 0
import argparse
from pose_detector import PoseDetector
from analytics import Analytics
from logger import EventLogger
import cv2
import time


def main(source=0):
    cap = cv2.VideoCapture(source)
    pd = PoseDetector()
    analytics = Analytics()
    logger = EventLogger('events_log.json')
    start_ts = time.time()
    person_id = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        ts = time.time()
        persons = pd.process(frame)  # list of dicts: bbox, pose, keypoints
        # update analytics
        analytics.update(persons, ts)
        # draw overlays
        for p in persons:
            x1,y1,x2,y2 = p.get('bbox', (0,0,0,0))
            status = p.get('status','Unknown')
            color = (0,255,0)
            if status == 'Bent': color = (0,255,255)
            if status == 'Lying' or p.get('using_phone',False): color = (0,0,255)
            cv2.rectangle(frame, (int(x1),int(y1)), (int(x2),int(y2)), color, 2)
            cv2.putText(frame, status, (int(x1), int(y1)-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        # render mini-panel
        panel_txt = f"People: {len(persons)} | Standing:{analytics.counts.get('Standing',0)} Sitting:{analytics.counts.get('Sitting',0)} Bent:{analytics.counts.get('Bent',0)} Lying:{analytics.counts.get('Lying',0)}"
        cv2.putText(frame, panel_txt, (10,30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
        cv2.imshow('Heimdall', frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
    cap.release()
    cv2.destroyAllWindows()
    analytics.save_stats(os.path.join('report','stats.json'))
    logger.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', default=0, help='Video source (0 for webcam or path to file)')
    args = parser.parse_args()
    main(args.source)
