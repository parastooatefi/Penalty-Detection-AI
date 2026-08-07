import math


def box_center(bbox):
    x1, y1, x2, y2 = bbox
    return (x1 + x2) / 2, (y1 + y2) / 2


def box_height(bbox):
    x1, y1, x2, y2 = bbox
    return y2 - y1


def distance(p1, p2):
    return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)


def boxes_overlap_or_close(bbox1, bbox2, threshold=100):

    c1 = box_center(bbox1)
    c2 = box_center(bbox2)

    dist = distance(c1, c2)

    h1 = box_height(bbox1)
    h2 = box_height(bbox2)

    avg_h = (h1 + h2) / 2

    return dist < max(threshold, avg_h * 0.85), dist

def detect_merged_foul(current_players, ball_x, ball_y):
             
    if len(current_players) != 1:
        return None

    pid = list(current_players.keys())[0]
    p = current_players[pid]
    x1, y1, x2, y2 = p["bbox"]
    w = x2 - x1
    h = y2 - y1
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2

    if ball_x is not None and ball_y is not None:
        dist = ((cx - ball_x) ** 2 + (cy - ball_y) ** 2) ** 0.5
    else:
        dist = 999

                           # باکس پهن = احتمال دو نفر داخل یک باکس
    if w > h * 0.65 and w > 70:
         if dist < 150 or dist == 999:
             return {
                 "collision_found": True,
                 "player_a": pid,
                 "player_b": pid,
                 "ball_owner_id": pid,
                 "other_id": pid,
                  "penalty_score": 55,
                  "dist_players": 0,
                  "owner_dist": dist,
            }
    return None


def detect_collision(current_players, ball_x, ball_y): 
    ids = list(current_players.keys())
    if len(ids) < 2:
        return None

    best = None

    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            id1, id2 = ids[i], ids[j]
            p1 = current_players[id1]
            p2 = current_players[id2]

            team1 = p1.get("team", "unknown")
            team2 = p2.get("team", "unknown")

            different_teams = (
                team1 != team2
                and team1 != "unknown"
                and team2 != "unknown"
            )

            close, dist_players = boxes_overlap_or_close(
                p1["bbox"], p2["bbox"], threshold=70
            )
            if not close:
                continue

            c1 = box_center(p1["bbox"])
            c2 = box_center(p2["bbox"])
            h1=box_height(p1["bbox"])
            h2=box_height(p2["bbox"])
            if h1<h2*0.75:
                fallen_id=id2
                fouler_id=id1
                fallen_h=h2
                fouler_h=h2
            elif h2<h1 *0.82:
                fallen_id=id2
                fouler_id=id1
                fallen_h=h2
                fouler_h=h1

            else:
                if dist_players>55:
                    continue
                if h1>=h2:
                    fouler_id,fallen_id=id1,id2
                    fouler_h,fallen_h=h1,h2
                else:
                    fouler_id,fallen_id=id2,id1
                    fouler_h,fallen_h=h2,h1

                                     # توپ اختیاری
            if ball_x is not None and ball_y is not None:
                 d1 = distance(c1, (ball_x, ball_y))
                 d2 = distance(c2, (ball_x, ball_y))
                 ball_owner_id=id1 if d1<=d2 else id2
                 ball_dist=min(d1,d2)
            else:
                 ball_owner_id=None
                 ball_dist=999
            score=0    

            
                            # نزدیکی دو بازیکن
            if dist_players < 35:
                score += 50
            elif dist_players < 50:
                 score += 40
            else:
                 score += 15
            height_ratio=fallen_h/(fouler_h+1)
                                   # نزدیکی به توپ
            if height_ratio<0.55:
                 score += 30
            elif height_ratio<0.70:
                score += 20

            if height_ratio<0.85:
                score += 10
            if different_teams:
               score+=20
            else:
                score-=25   
                          # یکی کوتاه‌تر (افتاده)
            

            

            score = min(max(score,0), 100)

            candidate = {
                "collision_found": True,
                "player_a": id1,
                "player_b": id2,
                 "ball_owner_id": ball_owner_id,
                 "penalty_score": score,
                 "dist_players": dist_players,
                 "owner_dist": ball_dist,
            }

            if best is None or score > best["penalty_score"]:
                best = candidate

    return best
