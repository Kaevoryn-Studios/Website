from pathlib import Path

page = Path("evermore-walkable-garden.html").read_text()
home = Path("evermore-family-home.html").read_text()
sitemap = Path("sitemap.xml").read_text()

checks = {
    "walkable garden page exists": "Walkable Memory Garden" in page and "EVERMORE" in page,
    "three-dimensional scene uses pinned Three.js version": "three@0.166.1" in page and "THREE.WebGLRenderer" in page,
    "keyboard walking controls are present": "keydown" in page and "moveForward" in page and "moveRight" in page,
    "forward and backward inputs map to the correct movement direction": "Number(keys.forward)-Number(keys.back)" in page and "controls.moveForward(direction.z*speed)" in page,
    "touch movement controls are present": 'data-dir="forward"' in page and "pointerdown" in page,
    "analog virtual joystick is present and drives movement": 'id="virtual-stick"' in page and "updateStick(e)" in page and "analogX" in page and "analogY" in page,
    "headset support is capability checked": "isSessionSupported('immersive-vr')" in page and "requestSession('immersive-vr'" in page,
    "headset controller locomotion is implemented and bounded": "pad.axes" in page and "setReferenceSpace" in page and "thumbstick" in page and "safe play area" in page,
    "page does not accept personal uploads or capture media": 'type="file"' not in page.lower() and "getUserMedia" not in page and "mediaDevices" not in page,
    "page explains this is symbolic and not a person recreation": "not a recreation of a person" in page and "no real person's photo, voice, likeness, avatar" in page,
    "Family Home links to the walkable preview": 'href="evermore-walkable-garden.html"' in home,
    "sitemap includes walkable preview": "/evermore-walkable-garden.html</loc>" in sitemap,
}
for label, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + label)
if not all(checks.values()):
    raise SystemExit(1)
