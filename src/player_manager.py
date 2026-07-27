players = {}

def update_player(track_id, color, center_x, center_y,x1,y1,x2,y2):
     global players
     if track_id not in players:
        players[track_id] = {
            "team": color,
            "positions": [],
            "frames_seen": 1,
            "bbox": (x1,y1,x2,y2)
       }

     else:
        players[track_id]["frames_seen"] += 1

     players[track_id]["positions"].append((center_x, center_y))
     players[track_id]["bbox"]=(x1,y1,x2,y2)

     return players 