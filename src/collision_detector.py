import math

def box_center(bbox):
    x1, y1, x2, y2 = bbox
    return (x1 + x2) / 2, (y1 + y2) / 2


def box_height(bbox):
    x1, y1, x2, y2 = bbox
    return y2 - y1


def distance(p1, p2):
    return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)


def boxes_overlap_or_close(bbox1, bbox2, threshold=80):
    """آیا دو باکس به هم نزدیک یا روی هم هستند؟"""
    c1 = box_center(bbox1)
    c2 = box_center(bbox2)
    dist = distance(c1, c2)

    h1 = box_height(bbox1)
    h2 = box_height(bbox2)
    avg_h = (h1 + h2) / 2

    # اگر فاصله مراکز کمتر از حدود قد بازیکن باشد → برخورد
    return dist < max(threshold, avg_h * 0.7), dist


def detect_collision(current_players, ball_x, ball_y):
    """
      بین بازیکن‌های فریم فعلی، برخورد را پیدا می‌کند.
                                                 خروجی:  
       collision_found: bool
       player_a, player_b: دو ID درگیر
       ball_owner_id: نزدیک‌تر به توپ در لحظه برخورد
       penalty_score: 0 تا 100
    """
    ids = list(current_players.keys())
    if len(ids) < 2 or ball_x is None or ball_y is None:
        return None

    best = None

    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            id1, id2 = ids[i], ids[j]
            p1 = current_players[id1]
            p2 = current_players[id2]

            team1 = p1.get("team", "unknown")
            team2 = p2.get("team", "unknown")

                            # ترجیحاً دو تیم مختلف
            different_teams = (
               team1 != team2
               and team1 != "unknown"
               and team2 != "unknown"
            )

            close, dist_players = boxes_overlap_or_close(
               p1["bbox"], p2["bbox"]
            )
            if not close:
                 continue

                         # فاصله هر کدام تا توپ
            c1 = box_center(p1["bbox"])
            c2 = box_center(p2["bbox"])
            d1 = distance(c1, (ball_x, ball_y))
            d2 = distance(c2, (ball_x, ball_y))

                    # مالک توپ = نزدیک‌تر به توپ
            if d1 < d2:
               owner_id, other_id = id1, id2
               owner_dist, other_dist = d1, d2
               owner_h = box_height(p1["bbox"])
               other_h = box_height(p2["bbox"])
            else:
                owner_id, other_id = id2, id1
                owner_dist, other_dist = d2, d1
                owner_h = box_height(p2["bbox"])
                other_h = box_height(p1["bbox"])

                      # امتیاز پنالتی (ساده)
            score = 0

                          # برخورد نزدیک
            if dist_players < 50:
                    score += 30
            elif dist_players < 80:
                     score += 20
            else:
                     score += 10

                        # هر دو نزدیک توپ
            if owner_dist < 100:
                   score += 25
            if other_dist < 120:
                    score += 15

            #یکی کوتاه تر=احتمالا روی زمین افتاده
            if owner_h < other_h * 0.75:
                    score += 20 # مالک توپ افتاده
            elif other_h < owner_h * 0.75:
                     score += 15 # دیگری افتاده

                       # تیم‌های مختلف
            if different_teams:
                    score += 20

            score = min(score, 100)

            candidate = {
                     "collision_found": True,
                      "player_a": id1,
                       "player_b": id2,
                       "ball_owner_id": owner_id,
                       "other_id": other_id,
                       "penalty_score": score,
                       "dist_players": dist_players,
                       "owner_dist": owner_dist,
            }

            if best is None or score > best["penalty_score"]:
                best = candidate

    return best
