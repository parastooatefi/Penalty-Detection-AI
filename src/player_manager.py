players = {}
MAX_POSITION=30
MAX_MISSING_FRAMES=30
def find_similar_lost_player(color, center_x, center_y, frame_id, max_dist=120, max_missing=40):
    global players
    best_id = None
    best_score = float("inf")
    

    for pid, data in players.items():
        missing = frame_id - data["last_seen"]
        if missing <2 or missing > max_missing:
           continue
        if data["team"] != color and data["team"]!="unknown"and color !="unknown":
           continue
        if len(data["positions"]) == 0:
           continue

        px, py = data["positions"][-1]
        dist = ((px - center_x)**2 + (py - center_y)**2) ** 0.5
        score=dist+(missing*1.5)
        if dist < max_dist and dist < best_score:
            best_score = dist
            best_id = pid

    return best_id
def update_player(track_id, color, center_x, center_y,x1,y1,x2,y2,frame_id):
     global players
     if track_id not in players:
        old_id=find_similar_lost_player(color,center_x,center_y,frame_id)
        if old_id is not None:
            players[old_id]["last_seen"]=frame_id
            players[old_id]["bbox"]=(x1,y1,x2,y2)
            players[old_id]["positions"].append((center_x,center_y))
            if len(players[old_id]["positions"])>MAX_POSITION:
                players[old_id]["positions"]=players[old_id]["positions"][-MAX_POSITION:]
            return old_id
        players[track_id] = {
            "team": color,
            "positions": [],
            "frames_seen": 1,
            "bbox": (x1,y1,x2,y2),
            "last_seen":frame_id
       }
        return track_id
     else:
        players[track_id]["frames_seen"] += 1
        players[track_id]["last_seen"]=frame_id
        if color !="unknown":
            players[track_id]["team"]=color

        players[track_id]["positions"].append((center_x, center_y))
        players[track_id]["bbox"]=(x1,y1,x2,y2)
        if len(players[track_id]["positions"])>MAX_POSITION:
           players[track_id]["positions"]=players[track_id]["positions"][-MAX_POSITION:]

     return track_id
def cleanup_players(frame_id):
    global players
    to_delete=[
        pid for pid,data in players.items()
        if frame_id -data["last_seen"]>MAX_MISSING_FRAMES
    ]
    for pid in to_delete:
        del players[pid]