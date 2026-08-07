import cv2
import numpy as np
from ultralytics import YOLO
from Color_detection import get_dominant_color
from player_manager import update_player
from ball_detector import closest_player_to_ball
from field_detector import is_on_field
from field_detector import get_field_mask,is_on_field
from player_manager import cleanup_players
from collision_detector import detect_merged_foul
from player_manager import players
from collision_detector import detect_collision

model = YOLO("models/yolov8n.pt")
video_path = "data/videos/test.mp4"
cap = cv2.VideoCapture(video_path)
frame_id=0
foul_event=None
FOUL_HOLD_FRAMES=60
foul_hold_counter=0

while True:
   ret, frame = cap.read()
   if not ret:
    break
   frame_id+=1
   ball_x = None
   ball_y = None
   closest_id = None
   current_players = {}
   field_mask=get_field_mask(frame)
   h,w=field_mask.shape
   field_ratio=np.sum(field_mask>0)/(h*w)
   ON_FIELD_VIEW=field_ratio>=0.15
   if not ON_FIELD_VIEW:
      current_players={}
   results = model.track(
     frame,
     persist=True,
     tracker="botsort.yaml",
     classes=[0, 32], # فقط person و ball
     conf=0.4,
     iou=0.5,
     verbose=False
   )

   boxes = results[0].boxes

   if boxes is not None and boxes.id is not None:
      for box, track_id, cls in zip(boxes.xyxy, boxes.id, boxes.cls):
         x1, y1, x2, y2 = map(int, box)
         class_id = int(cls)
         track_id = int(track_id)

# ---------- توپ ----------
         if class_id == 32:
           ball_x = int((x1 + x2) / 2)
           ball_y = int((y1 + y2) / 2)
           continue

         
# ---------- بازیکن ----------
         if class_id == 0:
            if y2 <= y1 or x2 <= x1:
               continue
            if not ON_FIELD_VIEW:
               continue
            if not is_on_field(x1,y1,x2,y2,field_mask):
               continue
            player_crop = frame[y1:y2, x1:x2]
            if player_crop.size == 0:
                 continue
            
            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2
            height = y2 - y1
            width = x2 - x1

# تماشاگرها معمولاً کوچک‌تر یا در بالای تصویر هستند
            near_ball=False
            if ball_x is not None and ball_y is not None:
               dist_to_ball=((center_x-ball_x)**2+(center_y-ball_y)**2)**0.5
               near_ball=dist_to_ball<180
            if height < 28 or width<15:
               continue
            if height<48 and not near_ball and not foul_locked:
               continue
            aspect=height/(width+1)
            if aspect<0.9 and not near_ball and not foul_locked:
               continue
            
            if center_y < h * 0.38: # ۲۵٪ بالای تصویر (سکوها)
               continue
            

# فیلتر چمن (پاها)
            
# فیلتر زمین
            

            
            color=get_dominant_color(player_crop)
            final_id = update_player(
                track_id,
                color,
                center_x,
                center_y,
               x1, y1, x2, y2,frame_id
            )
            current_players[final_id] = players[final_id]
   cleanup_players(frame_id)
   print(f"players in frame:{list(current_players.keys())}")
   collision=detect_collision(current_players,ball_x,ball_y)
   if collision is None:
       collision=detect_merged_foul(current_players,ball_x,ball_y)
   print(f"collision result:{collision}")   
   if collision is not None and collision.get("penalty_score",0) >= 20:
        if not foul_locked:
            foul_event = collision
            foul_locked = True
            foul_hold_counter = FOUL_HOLD_FRAMES
            print("=" * 50)
            print("FOUL DETECTED!")
            print(f" Foul Owner (خطاکننده) : {collision.get('fouler_id')}")
            print(f" Fallen Player (مصدوم) : {collision.get('fallen_id')}")
            print(f" Ball Owner (مالک توپ) : {collision.get('ball_owner_id')}")
            print(f" Penalty Probability : {collision.get('penalty_score')}%")
            print("=" * 50)

# نگه داشتن foul


# نگه داشتن foul برای چند فریم
   if foul_hold_counter > 0:
        foul_hold_counter -= 1
   else:
       foul_locked = False
       foul_event = None
   annotated_frame = frame.copy()
   for pid, pdata in current_players.items():
       x1,y1,x2,y2=map(int,pdata["bbox"])
       
       cv2.rectangle(annotated_frame,(x1,y1),(x2,y2),(255,0,0),2)
       cv2.putText(
          annotated_frame,
          f"ID:{pid}",
          (x1, max(20,y1-10)),
          cv2.FONT_HERSHEY_COMPLEX,
          0.6,
          (255,0,0),
          2
       )
   if ball_x is not None and ball_y is not None:
      cv2.circle(annotated_frame,(int(ball_x),int(ball_y)),8,(0,0,255),-1)
   

   if foul_event is not None and foul_event.get("fouler_id") is not None:
       display_owner = foul_event["fouler_id"]
       display_score = foul_event["penalty_score"]
       label=f"FOUL OWNER:{display_owner} {display_score}%"
       if display_owner in players:
           x1, y1, x2, y2 = map(int, players[display_owner]["bbox"])
           

           cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (0,255,0), 3)
           cv2.putText(annotated_frame,
                       label,
                      (x1, max(20,y1-10)),
                     cv2.FONT_HERSHEY_SIMPLEX, 0.7,(0,255,0),
                     2
            )
       else:
              cv2.putText(
                  annotated_frame,
                  label,
                  (30,40),
                  cv2.FONT_HERSHEY_SIMPLEX,
                  0.8,
                  (0,255,0),
                  2
               )

       

        

 # ---------- نمایش (همیشه) ----------
   display_frame = cv2.resize(annotated_frame, (960, 540))
   cv2.imshow("Tracking", display_frame)

   if cv2.waitKey(1) & 0xFF == ord("q"):
     break

cap.release()
cv2.destroyAllWindows()
