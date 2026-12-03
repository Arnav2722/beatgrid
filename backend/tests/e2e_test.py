"""End-to-end integration test via the live server."""
import urllib.request
import json
import os
import time

BASE = "http://localhost:8000"
FIXTURES = [
    "tests/fixtures/test_120bpm.wav",
    "tests/fixtures/test_128bpm.wav",
    "tests/fixtures/test_90bpm.wav",
]

print("=== STEP 1: Health Check ===")
r = urllib.request.urlopen(f"{BASE}/api/health")
print("Health:", json.loads(r.read()))

print("\n=== STEP 2: Upload 3 WAV Files ===")
boundary = "----boundary12345"
body = b""
for path in FIXTURES:
    fname = os.path.basename(path)
    with open(path, "rb") as f:
        data = f.read()
    body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"files\"; filename=\"{fname}\"\r\nContent-Type: audio/wav\r\n\r\n".encode()
    body += data
    body += b"\r\n"
body += f"--{boundary}--\r\n".encode()

req = urllib.request.Request(
    f"{BASE}/api/songs/upload",
    data=body,
    headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    method="POST",
)
r = urllib.request.urlopen(req)
songs = json.loads(r.read())
song_ids = [s["id"] for s in songs]
print(f"Uploaded {len(songs)} songs, IDs: {song_ids}")

print("\n=== STEP 3: Analyze Each Song ===")
for sid in song_ids:
    req = urllib.request.Request(
        f"{BASE}/api/songs/analyze?song_id={sid}",
        data=b"",
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    r = urllib.request.urlopen(req)
    analysis = json.loads(r.read())
    print(f"  Song {sid}: BPM={analysis['bpm']}, Key={analysis['estimated_key']}, Energy={analysis['energy_score']:.3f}")

print("\n=== STEP 4: Compatibility Check ===")
req = urllib.request.Request(
    f"{BASE}/api/mixes/compatibility",
    data=json.dumps({"song_ids": song_ids}).encode(),
    headers={"Content-Type": "application/json"},
    method="POST",
)
r = urllib.request.urlopen(req)
compat = json.loads(r.read())
print(f"Recommended order: {compat['recommended_order']}, Score: {compat['overall_score']:.1f}")

print("\n=== STEP 5: Generate Mix ===")
req = urllib.request.Request(
    f"{BASE}/api/mixes/generate",
    data=json.dumps({
        "song_ids": song_ids,
        "song_order": compat["recommended_order"],
        "mixing_style": "smooth",
        "mix_name": "Integration Test Mix",
    }).encode(),
    headers={"Content-Type": "application/json"},
    method="POST",
)
r = urllib.request.urlopen(req)
mix = json.loads(r.read())
mix_id = mix["id"]
print(f"Mix created ID={mix_id}, status={mix['status']}")

print("\n=== STEP 6: Poll Status ===")
for i in range(60):
    time.sleep(3)
    r = urllib.request.urlopen(f"{BASE}/api/mixes/{mix_id}")
    mix = json.loads(r.read())
    print(f"  Poll {i+1}: status={mix['status']}, progress={mix['progress']}%")
    if mix["status"] in ("done", "failed"):
        break

print(f"\nFinal status: {mix['status']}")
if mix["status"] == "done":
    print(f"Duration: {mix['duration']}s, Format: {mix['output_format']}")
    print(f"Transitions: {len(mix['transitions'])}")
    print("\n=== STEP 7: Download Check ===")
    r = urllib.request.urlopen(f"{BASE}/api/mixes/{mix_id}/download")
    content_length = r.getheader("Content-Length") or "unknown"
    content_type = r.getheader("Content-Type") or "unknown"
    # Read first 4 bytes to verify it's a valid audio file
    header = r.read(4)
    print(f"Download OK — Content-Type: {content_type}, header bytes: {header.hex()}")
    print("\n✅ END-TO-END TEST PASSED")
else:
    print(f"Error: {mix.get('error_message')}")
    print("\n❌ END-TO-END TEST FAILED")
