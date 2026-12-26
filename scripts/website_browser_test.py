#!/usr/bin/env python3
"""Real-browser checks for the multi-page Kaevoryn Studios website."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
from contextlib import contextmanager
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

class QuietHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)
    def log_message(self, *_args):
        pass

@contextmanager
def local_site():
    server = ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}/"
    finally:
        server.shutdown()
        thread.join(timeout=2)
        server.server_close()

def require(condition, message):
    if not condition:
        raise AssertionError(message)
    print(f"PASS: {message}")

with local_site() as url, sync_playwright() as p:
    browser = p.chromium.launch()
    for label, width, height in (("small phone",320,720),("phone",390,844),("tablet",768,1024),("desktop",1440,900)):
        page = browser.new_page(viewport={"width":width,"height":height}, reduced_motion="reduce")
        page.goto(url, wait_until="networkidle")
        require(page.locator("nav[aria-label='Primary navigation']").is_visible(), f"{label}: primary navigation is visible")
        require(page.locator('nav[aria-label="Primary navigation"] a[aria-current="page"][href="index.html"]').count() == 1, f"{label}: homepage is identified as the current page")
        page.keyboard.press("Tab")
        require(page.locator(".skip-link").evaluate("(el) => el === document.activeElement"), f"{label}: keyboard users can focus the skip link first")
        require(page.locator(".skip-link").is_visible(), f"{label}: focused skip link is visible")
        require(page.locator("#main-content").is_visible(), f"{label}: main content is visible")
        for href in ("projects.html","explore.html","vision.html","invitation.html","contact.html"):
            link = page.locator(f'nav[aria-label="Primary navigation"] a[href="{href}"]')
            require(link.is_visible(), f"{label}: {href} has a visible navigation link")
            require(link.get_attribute("href") == href, f"{label}: {href} navigates to a separate page, not a homepage anchor")
        page.locator('nav[aria-label="Primary navigation"] a[href="projects.html"]').click()
        require(urlparse(page.url).path.endswith("/projects.html") and not urlparse(page.url).fragment, f"{label}: clicking Projects opens a separate page without anchor scrolling")
        page.goto(url, wait_until="networkidle")
        cards = page.locator(".portal-card")
        require(cards.count() >= 6, f"{label}: homepage presents at least six clickable destinations ({cards.count()} found)")
        require(cards.evaluate_all("(els) => els.every(el => el.matches('a[href]'))"), f"{label}: every portal destination is a clickable link")
        require(page.locator('.portal-card[href="infinity-guest-app.html"]').count() == 1, f"{label}: MY INFINITY has a single homepage destination")
        dims = page.evaluate("() => ({viewport:document.documentElement.clientWidth,document:document.documentElement.scrollWidth})")
        require(dims["document"] <= dims["viewport"] + 1, f"{label}: no horizontal overflow ({dims['document']}px / {dims['viewport']}px)")
        page.goto(url+"projects.html", wait_until="networkidle")
        require(page.locator('nav[aria-label="Primary navigation"] a[aria-current="page"][href="projects.html"]').count() == 1, f"{label}: project directory is identified as the current page")
        for path in ("projects/infinity-vision-ai.html","projects/escape-from-the-nightmare-forge.html","projects/infinity-motion-studio.html"):
            require(page.locator(f'a[href="{path}"]').count() == 1, f"{label}: project directory links to {path}")
        page.goto(url+"explore.html", wait_until="networkidle")
        require(page.locator('nav[aria-label="Primary navigation"] a[aria-current="page"][href="explore.html"]').count() == 1, f"{label}: Explore is identified as the current page")
        for path in ("games.html","worlds.html","music.html","shows.html","films.html","software.html"):
            require(page.locator(f'a[href="{path}"]').count() >= 1, f"{label}: Explore links to {path}")
        for path in ("games.html","worlds.html","music.html","shows.html","films.html","software.html"):
            page.goto(url+path, wait_until="networkidle")
            if path == "shows.html":
                require(page.locator('nav[aria-label="Primary navigation"] a[aria-current="page"][href="shows.html"]').count() == 1, f"{label}: Shows is identified as the current page")
            else:
                require(page.locator('nav[aria-label="Primary navigation"] a[aria-current="location"][href="explore.html"]').count() == 1, f"{label}: {path} marks Explore as the active section")
            require(page.locator("#main-content h1").is_visible(), f"{label}: {path} has a visible main heading")
        page.goto(url+"invitation.html", wait_until="networkidle")
        page.get_by_role("button", name="ACCEPT THE INVITATION").click()
        require(page.locator(".dreamer-path").count() == 4 and page.locator("#dreamer-paths").is_visible(), f"{label}: invitation reveals four dreamer paths")
        page.locator(".dreamer-path[data-path='World Builder']").click()
        require("World Builder" in page.locator("#dreamer-selection").inner_text(), f"{label}: selected dreamer path is confirmed")
        require("path=World%20Builder" in page.locator("#dreamer-contact").get_attribute("href"), f"{label}: selected path is carried to contact")
        page.locator("#dreamer-contact").click()
        require("Your chosen path: World Builder" in page.locator("#selected-path").inner_text(), f"{label}: contact page acknowledges the selected path")
        require("World%20Builder" in page.locator("#contact-email").get_attribute("href"), f"{label}: contact email is prefilled for the selected path")
        page.close()
    # Exercise the Infinity Passport collection, celebration, badge unlocks, and persistence.
    passport = browser.new_page(viewport={"width":390,"height":844}, reduced_motion="reduce")
    passport_errors = []
    passport.on("pageerror", lambda error: passport_errors.append(str(error)))
    passport.add_init_script("""if (!localStorage.getItem('kaevoryn.infinityPassport.v1')) localStorage.setItem('kaevoryn.infinityPassport.v1', JSON.stringify({stamps:['kingdoms-entry','citadel','lantern-lake','starlight','whispering-ruins']}));""")
    passport.goto(url+"infinity-passport.html", wait_until="networkidle")
    require(passport.locator("#progressText").inner_text() == "5 of 16 stamps collected.", "Infinity Passport restores an existing five-stamp collection")
    require(passport.locator("#badgeCount").inner_text() == "3", "Infinity Passport calculates the three already-earned badges")
    passport.locator(".stamp button").filter(has_text="Collect stamp").first.click()
    require(passport.locator("#progressText").inner_text() == "6 of 16 stamps collected.", "collecting a stamp updates passport progress")
    require(passport.locator("#stampCelebration").is_visible(), "collecting a stamp opens the celebration")
    require("Portal Plaza" in passport.locator("#celebrationTitle").inner_text(), "celebration identifies the newly collected destination")
    passport.locator("#closeCelebration").click()
    require(passport.locator("#stampCelebration").is_hidden(), "guest can dismiss the stamp celebration")
    passport.reload(wait_until="networkidle")
    require(passport.locator("#progressText").inner_text() == "6 of 16 stamps collected.", "new passport stamp persists after reload")
    require(passport.locator("#achievementSummary strong").inner_text() == "Next milestone: World Hopper", "achievement gallery points to the next milestone")
    passport.locator(".stamp[data-stamp=\"afterdark-entry\"] button").click()
    passport.locator("#closeCelebration").click()
    passport.locator(".stamp[data-stamp=\"wilds-entry\"] button").click()
    require("World Hopper" in passport.locator("#celebrationDescription").inner_text(), "collecting across all four parks celebrates the World Hopper badge")
    require(not passport_errors, f"Infinity Passport has no uncaught browser errors: {passport_errors}")
    passport.close()
    # Exercise the connected MY INFINITY guest tools at a phone-sized viewport.
    qa = browser.new_page(viewport={"width":390,"height":844}, accept_downloads=True)
    qa.add_init_script("""(() => {
        if (localStorage.getItem("__myInfinityQaSeeded")) return;
        localStorage.setItem("__myInfinityQaSeeded", "1");
        localStorage.setItem("kaevorynInfinityGuestProfile.v1", JSON.stringify({name:"Dreamer QA"}));
        localStorage.setItem("kaevorynInfinityJourney", JSON.stringify({start:"09:15",hopBuffer:30,stops:[
            {name:"Golden Gateway",park:"kingdoms",duration:45},
            {name:"Portal Breaker",park:"beyond",duration:30}
        ]}));
        localStorage.setItem("kaevorynInfinityGuestReminders.v1", JSON.stringify([]));
    })();""")
    page_errors = []
    qa.on("pageerror", lambda error: page_errors.append(str(error)))
    qa.goto(url+"infinity-guest-app.html", wait_until="networkidle")
    viewport_audit = qa.evaluate("""() => ({
        viewport: document.documentElement.clientWidth,
        document: document.documentElement.scrollWidth,
        main: Math.round(document.querySelector('main.infinity-app').getBoundingClientRect().width),
        header: Math.round(document.querySelector('.site-header').getBoundingClientRect().width),
        tabbar: Math.round(document.querySelector('.my-infinity-tabbar').getBoundingClientRect().width)
    })""")
    require(viewport_audit["document"] <= viewport_audit["viewport"] + 1,
            f"MY INFINITY phone viewport has no horizontal page overflow ({viewport_audit})")
    require(viewport_audit["main"] <= viewport_audit["viewport"] + 1,
            f"MY INFINITY main canvas fits the phone width ({viewport_audit})")
    require(qa.locator("#welcomeTitle").inner_text() == "Welcome, Dreamer QA.", "MY INFINITY dashboard reads the saved guest profile")
    require("09:15" in qa.locator("#dayTimeline").inner_text() and "10:30" in qa.locator("#dayTimeline").inner_text(), "MY INFINITY timeline calculates itinerary and park-hop times")
    qa.locator("#guestName").fill("Christmas Dreamer")
    qa.locator("#saveName").click()
    require("Christmas Dreamer" in qa.locator("#welcomeTitle").inner_text(), "MY INFINITY profile save updates the welcome")
    qa.goto(url+"infinity-interactive-park-map.html", wait_until="networkidle")
    qa.locator('.park[data-park="wilds"]').click()
    require("Wilds" in qa.locator("#mapTitle").inner_text(), "interactive map switches to the Wilds park")
    qa.locator("#addStop").click()
    added = qa.evaluate("JSON.parse(localStorage.getItem('kaevorynInfinityJourney')).stops")
    require(len(added) == 3, "interactive map adds a destination without replacing existing itinerary stops")
    qa.goto(url+"infinity-notifications.html", wait_until="networkidle")
    qa.locator("#reminderTitle").fill("Meet at the plaza")
    qa.locator("#reminderNote").fill("Christmas park visit reminder")
    qa.locator("#reminderForm button[type='submit']").click()
    require(qa.locator("#reminders").get_by_text("Meet at the plaza").count() == 1, "guest notice center saves a personal reminder")
    qa.reload(wait_until="networkidle")
    require(qa.locator("#reminders").get_by_text("Meet at the plaza").count() == 1, "personal reminders persist after page reload")
    qa.locator("#reminders button[data-remove='0']").click()
    require(qa.locator("#reminders").get_by_text("Meet at the plaza").count() == 0, "guest can remove a personal reminder")
    qa.goto(url+"infinity-backup-restore.html", wait_until="networkidle")
    with qa.expect_download() as download_info:
        qa.locator("#exportBtn").click()
    backup_download = download_info.value
    require(backup_download.suggested_filename.endswith(".json"), "backup center exports a downloadable JSON file")
    qa.locator("#backupFile").set_input_files({
        "name":"my-infinity-qa.json",
        "mimeType":"application/json",
        "buffer":b'{"format":"MY-INFINITY-GUEST-BACKUP","version":1,"records":{"kaevorynInfinityGuestReminders.v1":[{"title":"Restored reminder","when":"","note":""}]}}'
    })
    qa.wait_for_function("document.querySelector('#preview').innerText.includes('Guest personal reminders')")
    require("Guest personal reminders" in qa.locator("#preview").inner_text(), "backup restore previews the included reminder section")
    require(qa.locator("#restoreBtn").is_disabled(), "backup restore remains disabled before explicit confirmation")
    qa.locator("#replaceConfirm").check()
    require(qa.locator("#restoreBtn").is_enabled(), "backup restore requires and accepts explicit confirmation")
    qa.locator("#restoreBtn").click()
    restored = qa.evaluate("JSON.parse(localStorage.getItem('kaevorynInfinityGuestReminders.v1'))")
    require(restored[0]["title"] == "Restored reminder", "backup restore recovers the selected local reminder record")
    require(not page_errors, f"MY INFINITY guest flows have no uncaught browser errors: {page_errors}")
    qa.close()

    # Park-wide experience hub: itinerary, wayfinder, accessible route, VR preferences, and tunnel concept.
    center = browser.new_page(viewport={"width":390,"height":844}, reduced_motion="reduce")
    center_errors = []
    center.on("pageerror", lambda error: center_errors.append(str(error)))
    center.goto(url+"infinity-experience-center.html", wait_until="networkidle")
    require(center.locator("#rides").is_visible(), "Experience Center loads its attraction section")
    center.locator('[data-add]').first.click()
    require(center.locator("#itinerary .saved").count() == 1, "Experience Center adds an attraction to the itinerary")
    center.reload(wait_until="networkidle")
    require(center.locator("#itinerary .saved").count() == 1, "Experience Center itinerary persists after reload")
    center.locator("#mapSearch").fill("Wilds")
    require(center.locator(".stop:visible").count() == 1, "Experience Center wayfinder filters destinations")
    center.locator(".stop:visible").click()
    require("Wilds" in center.locator("#routeResult").inner_text(), "Experience Center wayfinder returns the selected destination route")
    center.locator("#accessibleRoute").check()
    require("gentler" in center.locator("#routeResult").inner_text().lower() or "accessible" in center.locator("#routeResult").inner_text().lower(), "Experience Center accessible-route option updates the route guidance")
    center.locator('[data-node="Wilds Station"]').click()
    require("Wilds Station" in center.locator("#tunnelResult").inner_text(), "underground concept responds to station selection")
    center.locator("#vrMove").select_option("teleport")
    center.locator("#vrReduce").check()
    center.locator("#saveVR").click()
    require("saved" in center.locator("#vrStatus").inner_text().lower(), "VR comfort preferences save locally")
    require(not center_errors, f"Experience Center has no uncaught browser errors: {center_errors}")
    center.close()

    # Infinity Worlds: ride selection, ride launch/reset, show scene, map, and character greeting.
    worlds = browser.new_page(viewport={"width":390,"height":844}, reduced_motion="reduce")
    worlds_errors = []
    worlds.on("pageerror", lambda error: worlds_errors.append(str(error)))
    worlds.goto(url+"infinity-worlds.html", wait_until="networkidle")
    worlds.locator('[data-ride="river"]').click()
    require("River of Wonders" in worlds.locator("#rideStatus").inner_text(), "Infinity Worlds selects a ride")
    worlds.locator("#launchRide").click()
    require("boarding" in worlds.locator("#rideStatus").inner_text().lower(), "Infinity Worlds starts the ride preview")
    worlds.locator("#resetRide").click()
    require("boarding station" in worlds.locator("#rideStatus").inner_text(), "Infinity Worlds resets the ride vehicle")
    worlds.locator("#nextShow").click()
    require("scene 2 of 4" in worlds.locator("#showStatus").inner_text(), "Infinity Worlds advances the digital show preview")
    worlds.locator(".map-stop").last.click()
    require(worlds.locator(".map-stop[aria-pressed='true']").count() == 1, "Infinity Worlds map keeps one selected destination")
    worlds.locator('[data-guest]').first.click()
    require(worlds.locator("#guestStatus").inner_text() != "", "Infinity Worlds character greeting responds")
    require(not worlds_errors, f"Infinity Worlds has no uncaught browser errors: {worlds_errors}")
    worlds.close()

    # Infinity Companion: local checklist and park-day plan survive reload.
    companion = browser.new_page(viewport={"width":390,"height":844}, reduced_motion="reduce")
    companion_errors = []
    companion.on("pageerror", lambda error: companion_errors.append(str(error)))
    companion.goto(url+"infinity-companion.html", wait_until="networkidle")
    first_task = companion.locator("#checklist input[type='checkbox']").first
    first_task.check()
    companion.locator("#savePlan").click()
    require("Saved on this device" in companion.locator("#saveStatus").inner_text(), "Infinity Companion saves the park-day plan locally")
    companion.reload(wait_until="networkidle")
    require(companion.locator("#checklist input[type='checkbox']").first.is_checked(), "Infinity Companion restores a checked task after reload")
    companion.locator("#clearPlan").click()
    require(companion.locator("#checklist input[type='checkbox']:checked").count() == 0, "Infinity Companion clears checklist tasks")
    require(not companion_errors, f"Infinity Companion has no uncaught browser errors: {companion_errors}")
    companion.close()

    # The walkable Wilds must expose its movement and accessibility controls even without a headset.
    wilds = browser.new_page(viewport={"width":390,"height":844}, reduced_motion="reduce")
    wilds_errors = []
    wilds.on("pageerror", lambda error: wilds_errors.append(str(error)))
    wilds.goto(url+"wilds.html", wait_until="domcontentloaded")
    require(wilds.locator("#world").is_visible(), "Walkable Wilds renders its 3D canvas")
    require(wilds.locator("#joy").is_visible() and wilds.locator("#forward").is_visible(), "Walkable Wilds exposes touch movement controls")
    require(wilds.locator("#help").is_visible(), "Walkable Wilds exposes control instructions")
    require(wilds.locator("#vr").count() == 1, "Walkable Wilds includes a headset VR control")
    require(not wilds_errors, f"Walkable Wilds has no uncaught browser errors during startup: {wilds_errors}")
    wilds.close()


    # EVERMORE Living Memories: responsive intake preview, file selection, and explicit no-upload behavior.
    evermore = browser.new_page(viewport={"width":390,"height":844}, reduced_motion="reduce")
    evermore_errors = []
    evermore_requests = []
    evermore.on("pageerror", lambda error: evermore_errors.append(str(error)))
    evermore.on("request", lambda request: evermore_requests.append(request.url) if request.method != "GET" else None)
    evermore.goto(url+"evermore.html", wait_until="networkidle")
    require(evermore.locator("#living-memories-request").is_visible(), "EVERMORE exposes the Living Memories request section")
    require(evermore.locator("#evermore-intake-form").is_visible(), "EVERMORE guided intake preview is visible")
    require(evermore.locator("#evermore-intake-form button[type='submit']").inner_text() == "PREVIEW MY REQUEST", "EVERMORE labels the action as a preview, not a submission")
    require("Not accepting uploads yet" in evermore.locator(".evermore-intake-status").inner_text(), "EVERMORE clearly states that real uploads are not open")
    require(evermore.locator("#evermore-intake-form").get_attribute("action") is None, "EVERMORE preview form has no network submission target")
    evermore.locator("#evermore-loved-name").fill("Sample Loved One")
    evermore.locator("#evermore-story").fill("A sample memory for automated testing only.")
    evermore.locator("#evermore-intake-form button[type='submit']").click()
    require(evermore.locator("#evermore-preview-result").is_visible(), "EVERMORE explains that authorization acknowledgements are required")
    for name in ("authority", "photo-permission", "voice-permission", "ai-disclosure", "privacy"):
        evermore.locator(f"input[name='{name}']").check()
    evermore.locator("input[name='moment'][value='Dance together']").check()
    evermore.locator("#evermore-intake-form button[type='submit']").click()
    require("Preview ready for Sample Loved One" in evermore.locator("#evermore-preview-result").inner_text(), "EVERMORE produces a local preview after permission acknowledgements")
    require("Nothing has been uploaded, sent, or saved" in evermore.locator("#evermore-preview-result").inner_text(), "EVERMORE preview confirms no personal data is transmitted or stored")
    require(not evermore_requests, f"EVERMORE preview makes no non-GET network requests: {evermore_requests}")
    require(not evermore_errors, f"EVERMORE intake has no uncaught browser errors: {evermore_errors}")
    evermore.close()



    # EVERMORE Memory Vault: shared Kaevoryn account connection and safe signed-out state.
    vault = browser.new_page(viewport={"width":390,"height":844}, reduced_motion="reduce")
    vault_errors = []
    vault.on("pageerror", lambda error: vault_errors.append(str(error)))
    vault.route(
        "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.57.4/dist/umd/supabase.js",
        lambda route: route.fulfill(
            status=200,
            content_type="application/javascript",
            body="""window.supabase={createClient:(url,key)=>{window.__vaultConfig={url,key};return {auth:{getSession:async()=>({data:{session:null},error:null}),onAuthStateChange:()=>({data:{subscription:{unsubscribe(){}}}}),signInWithPassword:async()=>({data:{},error:{message:'test stub'}}),signUp:async()=>({data:{},error:{message:'test stub'}}),signOut:async()=>({error:null})},from:()=>({select:()=>({order:async()=>({data:[],error:null})})})};}};""",
        ),
    )
    vault.goto(url+"evermore-vault.html", wait_until="networkidle")
    
    require(vault.locator("#privacy-center").is_visible(), "EVERMORE Privacy & Safety Center is visible before sign-in")
    privacy_copy = vault.locator("#privacy-center").inner_text()
    require("Media uploads are closed" in privacy_copy, "EVERMORE privacy center clearly says media uploads are closed")
    require("published media-retention schedule" in privacy_copy, "EVERMORE privacy center discloses unfinished retention and withdrawal controls")
    require("No photo, voice, or video upload" in privacy_copy, "EVERMORE privacy center confirms there is no media processing")
    require(vault.locator("#auth-panel").is_visible(), "EVERMORE Vault shows sign-in while signed out")
    require(vault.locator("#app-panel").is_hidden(), "EVERMORE Vault keeps private memories hidden while signed out")
    require("same sign-in used by MY INFINITY" in vault.locator("body").inner_text(), "EVERMORE Vault explains the shared Kaevoryn account")
    config = vault.evaluate("() => window.__vaultConfig")
    require(config["url"] == "https://pbapbzmkzfvjqcpdjhnq.supabase.co", "EVERMORE Vault connects to the active Infinity Accounts project")
    require(config["key"] == "sb_publishable_okGe0nwpgc8C7qRBrnHUBw_Q5n4ic2o", "EVERMORE Vault uses the active project's publishable key")
    require(vault.locator('input[type="file"]').count() == 0, "EVERMORE Vault remains text-only with no media upload controls")
    require(vault.locator("#export-backup").count() == 1, "EVERMORE Vault includes a personal written-memory backup control")
    require(vault.locator("#cancel-memory-edit").count() == 1, "EVERMORE Vault includes a cancel control for memory editing")
    require(not vault_errors, f"EVERMORE Vault has no uncaught browser errors while signed out: {vault_errors}")
    vault.close()


    # EVERMORE signed-in demo state: exercise the new text-only story tools without real account data.
    vault_demo = browser.new_page(viewport={"width":390,"height":844}, reduced_motion="reduce")
    demo_errors = []
    vault_demo.on("pageerror", lambda error: demo_errors.append(str(error)))
    vault_demo.route(
        "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.57.4/dist/umd/supabase.js",
        lambda route: route.fulfill(
            status=200,
            content_type="application/javascript",
            body="""window.supabase={createClient:()=>({auth:{getSession:async()=>({data:{session:{user:{id:'test-user',email:'demo@example.test'}}},error:null}),onAuthStateChange:()=>({data:{subscription:{unsubscribe(){}}}}),signOut:async()=>({error:null})},from:()=>({select:()=>({order:async()=>({data:[],error:null})})})})};""",
        ),
    )
    vault_demo.goto(url+"evermore-vault.html", wait_until="networkidle")
    require(vault_demo.locator("#app-panel").is_visible(), "EVERMORE demo account reveals the private Vault tools")
    require(vault_demo.locator("#family-legacy-controls").is_visible(), "EVERMORE shows private album and Legacy Vault controls")
    vault_demo.locator("#show-timeline").click()
    require(vault_demo.locator("#timeline-view").is_visible(), "EVERMORE opens the Life Story Timeline")
    require("timeline will appear" in vault_demo.locator("#timeline-view").inner_text(), "EVERMORE timeline explains its empty state")
    vault_demo.locator("#show-cinema").click()
    require(vault_demo.locator("#cinema-view").is_visible(), "EVERMORE opens text-only Memory Cinema")
    require("Your first memory is waiting" in vault_demo.locator("#cinema-title").inner_text(), "EVERMORE Memory Cinema explains its empty state")
    vault_demo.locator("#start-letter").click()
    require(vault_demo.locator("#memory-type").input_value() == "letter", "EVERMORE letter starter selects the letter memory type")
    require("Dear" in vault_demo.locator("#memory-story").input_value(), "EVERMORE letter starter provides a guided writing prompt")
    vault_demo.locator("#start-interview").click()
    require(vault_demo.locator("#memory-type").input_value() == "family_interview", "EVERMORE family interview starter selects its memory type")
    require("future generations" in vault_demo.locator("#memory-story").input_value(), "EVERMORE family interview provides guided questions")
    require(vault_demo.locator('input[type="file"]').count() == 0, "EVERMORE story tools still expose no media upload input")
    require(not demo_errors, f"EVERMORE story tools have no uncaught browser errors: {demo_errors}")
    vault_demo.close()


    # EVERMORE shared family albums: signed-out safety and responsive entry point.
    shared = browser.new_page(viewport={"width":390,"height":844}, reduced_motion="reduce")
    shared_errors = []
    shared.on("pageerror", lambda error: shared_errors.append(str(error)))
    shared.route(
        "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.57.4/dist/umd/supabase.js",
        lambda route: route.fulfill(
            status=200,
            content_type="application/javascript",
            body="""window.supabase={createClient:()=>({auth:{getSession:async()=>({data:{session:null},error:null}),onAuthStateChange:()=>({data:{subscription:{unsubscribe(){}}}}),signInWithPassword:async()=>({data:{user:{id:'demo',email:'demo@example.test'}},error:null}),signOut:async()=>({error:null})},from:()=>({select:()=>({order:async()=>({data:[],error:null})})}),rpc:async()=>({data:null,error:null})})};""",
        ),
    )
    shared.goto(url+"evermore-family-albums.html", wait_until="networkidle")
    require(shared.locator("h1").inner_text() == "Shared Family Albums", "EVERMORE shared family albums page opens with its own heading")
    require(shared.locator("#auth-panel").is_visible(), "Shared albums require a signed-in Kaevoryn Account")
    require(shared.locator("#app").is_hidden(), "Shared album content stays hidden while signed out")
    require("written entries only" in shared.locator("body").inner_text().lower(), "Shared albums clearly disclose text-only scope")
    require(shared.locator('input[type="file"]').count() == 0, "Shared albums expose no media upload controls")
    dims = shared.evaluate("() => ({viewport:document.documentElement.clientWidth,document:document.documentElement.scrollWidth})")
    require(dims["document"] <= dims["viewport"] + 1, f"Shared albums fit a phone viewport without horizontal overflow ({dims})")
    require(not shared_errors, f"Shared album signed-out page has no uncaught browser errors: {shared_errors}")
    shared.close()


    # EVERMORE Family Review Center: owner-only dashboard and review interactions.
    review = browser.new_page(viewport={"width":390,"height":844}, reduced_motion="reduce")
    review_errors = []
    review.on("pageerror", lambda error: review_errors.append(str(error)))
    review.route(
        "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.57.4/dist/umd/supabase.js",
        lambda route: route.fulfill(
            status=200,
            content_type="application/javascript",
            body="""window.supabase={createClient:()=>({auth:{getSession:async()=>({data:{session:{user:{id:'owner-demo',email:'owner@example.test'}}},error:null}),onAuthStateChange:()=>({data:{subscription:{unsubscribe(){}}}}),signOut:async()=>({error:null})},from:(table)=>({select:()=>{const chain={eq:()=>chain,order:async()=>({data:table==='evermore_shared_albums'?[{id:'album-demo',title:'Family Stories',description:'A private album'}]:table==='evermore_shared_album_entries'?[{id:'entry-demo',author_id:'member-demo',title:'A childhood memory',story:'A sample story for browser testing.',memory_date:null,memory_type:'story',created_at:'2026-12-26T12:00:00Z'}]:[],error:null})};return chain;}}),rpc:async(name)=>({data:name==='evermore_list_shared_album_members'?[{user_id:'member-demo',email:'member@example.test',role:'viewer',joined_at:'2026-12-26T12:00:00Z'}]:true,error:null})})};""",
        ),
    )
    review.goto(url+"evermore-family-review.html", wait_until="networkidle")
    require(review.locator("h1").inner_text() == "Family Review Center", "EVERMORE Family Review Center opens")
    require(review.locator("#app").is_visible(), "Signed-in album owner sees the Family Review dashboard")
    require("A childhood memory" in review.locator("#albums").inner_text(), "Family Review Center displays pending written submissions")
    require("member@example.test" in review.locator("#albums").inner_text(), "Family Review Center displays album member access")
    require(review.locator('input[type="file"]').count() == 0, "Family Review Center has no media upload controls")
    dims = review.evaluate("() => ({viewport:document.documentElement.clientWidth,document:document.documentElement.scrollWidth})")
    require(dims["document"] <= dims["viewport"] + 1, f"Family Review Center fits a phone viewport ({dims})")
    review.get_by_role("button", name="APPROVE").click()
    require("Memory approved" in review.locator("#status").inner_text(), "Family Review Center can approve a pending memory through its RPC")
    require(not review_errors, f"Family Review Center has no uncaught browser errors: {review_errors}")
    review.close()

    browser.close()
print("Multi-page browser checks completed.")
