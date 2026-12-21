TRIAL_DAYS = ('2026-12-22','2026-12-23','2026-12-24')

def trial_limits(episode):
    if episode.get('publication_date') not in TRIAL_DAYS:
        return 240,300
    cue=episode.get('follow_cue') or {}
    for key in ('start_s','overlay_start_s'):
        v=cue.get(key)
        if type(v) not in (int,float) or not 30<=v<=45:
            raise ValueError('Check spoken and visible follow timings at 30 to 45 seconds')
    if abs(cue['start_s']-cue['overlay_start_s'])>.5:
        raise ValueError('Synchronise the spoken and visible request')
    for key in ('spoken','on_screen'):
        if not isinstance(cue.get(key),str) or 'follow' not in cue[key].lower().split():
            raise ValueError('Record the actual follow request')
    return 89.5,90.5

def verify_cue(episode,timing):
    limits=trial_limits(episode)
    if episode.get("publication_date") in TRIAL_DAYS:
        cue=episode["follow_cue"]
        phrases=[(a[0],a[3]) for a in timing["cues"] if "follow" in a[3].lower().split()]
        if not phrases or not 30<=phrases[0][0]<=45 or abs(phrases[0][0]-cue["start_s"])>.5:
            raise ValueError("Place first spoken Follow at the start of a timed phrase in the trial window")
    return limits
