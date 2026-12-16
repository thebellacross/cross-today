"""Validate the installed sender on the current release. Never queue a new edition."""
import os
import secrets
import subprocess
from datetime import datetime
from urllib.request import Request, urlopen
import json


def check_sender():
    import boundary
    import live
    import private_transfer as handoff
    from local_archive import TZ
    from music.common import ffmpeg

    if os.getenv("MIXER_RECEIVER_SECRET") or os.getenv("MIXER_ENABLE_DELIVERY") != "bycross.xyz/mixer":
        raise ValueError
    handoff.sender_key()
    cloud = boundary.install().Cloud()
    cloud.api("/internal/title-history")
    subprocess.run([ffmpeg(), "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print("Authenticated coordinator and verified delivery runtime.", flush=True)
    playback = live.playback_client()
    inbox = handoff.client()
    for client, own, other in ((playback, boundary.BUCKET, handoff.BUCKET),
                               (inbox, handoff.BUCKET, boundary.BUCKET)):
        client.list_objects_v2(Bucket=own, MaxKeys=1)
        try:
            client.list_objects_v2(Bucket=other, MaxKeys=1)
        except Exception as error:
            if getattr(error, "response", {}).get("Error", {}).get("Code") != "AccessDenied":
                raise
        else:
            raise PermissionError
        # A disposable, empty object outside the delivery and publication prefixes.
        key = "health/" + secrets.token_hex(24)
        client.put_object(Bucket=own, Key=key, Body=b"", IfNoneMatch="*")
        try:
            if client.head_object(Bucket=own, Key=key)["ContentLength"] != 0:
                raise ValueError
        finally:
            client.delete_object(Bucket=own, Key=key)
        if client.list_objects_v2(Bucket=own, Prefix=key, MaxKeys=1)["KeyCount"]:
            raise ValueError
    print("Both isolated storage credentials verified. Test objects removed.", flush=True)
    request = Request("https://bycross.xyz/mixer/listen/current", headers={"User-Agent": "PersonalMixer-ReleaseCheck/1.0"})
    with urlopen(request, timeout=30) as response:
        album = json.load(response)
    day = datetime.now(TZ).date().isoformat()
    if album["day"] != day or [t["n"] for t in album["tracks"]] != [1, 2, 3, 4, 5]:
        raise ValueError
    if boundary.committed(day, album)["version"] != 1:
        raise ValueError
    print("Current five-track publication and all listening objects verified.", flush=True)


if __name__ == "__main__":
    try:
        check_sender()
    except Exception:
        raise SystemExit("Sender verification failed. No edition requested.") from None
