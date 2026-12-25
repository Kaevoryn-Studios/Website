#!/usr/bin/env python3
"""Browser smoke tests for the MY INFINITY online account interface (Supabase mocked)."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
from contextlib import contextmanager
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

MOCK = r"""
export function createClient(){
  let session=null, listener=null;
  const user={id:'test-user-1',email:'dreamer@example.test',user_metadata:{display_name:'Dreamer'}};
  const auth={
    getSession:async()=>({data:{session}}),
    onAuthStateChange:(cb)=>{listener=cb;return {data:{subscription:{unsubscribe(){}}}}},
    signUp:async({email,options})=>{session={user:{...user,email,user_metadata:options.data}};if(listener)listener('SIGNED_IN',session);return {data:{session,user:session.user},error:null}},
    signInWithPassword:async({email})=>{session={user:{...user,email}};if(listener)listener('SIGNED_IN',session);return {data:{session},error:null}},
    resetPasswordForEmail:async()=>({error:null}),
    updateUser:async()=>({error:null}),
    signOut:async()=>{session=null;if(listener)listener('SIGNED_OUT',null);return {error:null}}
  };
  const from=()=>({
    upsert:async()=>({error:null}),
    update:()=>({eq:async()=>({error:null})}),
    select:()=>({eq:async()=>({data:[],error:null})})
  });
  return {auth,from};
}
"""

def require(condition, message):
    if not condition:
        raise AssertionError(message)
    print(f"PASS: {message}")

with local_site() as url, sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page()
    errors=[]
    page.on("pageerror",lambda error:errors.append(str(error)))
    page.route("https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/+esm",
               lambda route:route.fulfill(status=200,content_type="application/javascript",headers={"Access-Control-Allow-Origin":"*"},body=MOCK))
    page.goto(url+"infinity-auth.html",wait_until="networkidle")
    require(page.locator("#createAccount").count()==1,"account registration control is present")
    require(page.locator("#signIn").count()==1,"sign-in control is present")
    require(page.locator("#resetPassword").count()==1,"password recovery request control is present")
    require(page.locator("#cloudControls").is_hidden(),"cloud controls stay hidden before authentication")
    page.locator("#accountName").fill("Dreamer")
    page.locator("#accountEmail").fill("dreamer@example.test")
    page.locator("#accountPassword").fill("correct-horse-battery")
    page.locator("#createAccount").click()
    page.wait_for_function("!document.querySelector('#cloudControls').hidden")
    require("account" in page.locator("#accountStatus").inner_text().lower(),"registration reports account creation")
    require(page.locator("#uploadCloud").is_visible(),"cloud-save controls appear only after sign-in")
    page.evaluate("localStorage.setItem('kaevoryn.infinityPassport.v1', JSON.stringify({stamps:['test']}))")
    page.locator("#uploadCloud").click()
    page.wait_for_function("document.querySelector('#cloudStatus').innerText.includes('Saved 1 record')")
    require(True,"authenticated cloud-save action completes using the account client")
    page.locator("#resetPassword").click()
    require("reset email" in page.locator("#accountStatus").inner_text().lower(),"password recovery request returns a neutral confirmation")
    page.locator("#accountNewPassword").fill("a-new-safe-password")
    page.locator("#updatePassword").click()
    require("updated securely" in page.locator("#cloudStatus").inner_text().lower(),"password update action is available to an authenticated recovery session")
    page.locator("#signOut").click()
    page.wait_for_function("document.querySelector('#cloudControls').hidden")
    require(True,"sign-out hides private cloud controls")
    require(not errors,f"account page has no uncaught browser errors: {errors}")
    browser.close()
