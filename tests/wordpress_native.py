"""Shared native authentication and Global Styles helpers for disposable WordPress installations."""
import os
from urllib.parse import urlencode, urlsplit

def login_native(page, base, user=None, password=None):
    """Use the real login form and a lightweight authenticated native page.

    The dashboard can wait on unrelated feeds and assets. Authenticate
    once, verify the login redirect and session, then let each caller
    navigate to its own actual editor and assert that editor's readiness.
    """
    base = base.rstrip("/")
    target = base + "/wp-admin/profile.php"
    login = base + "/wp-login.php?" + urlencode({"redirect_to": target})
    login_page = page.goto(login, wait_until="domcontentloaded", timeout=90000)
    assert login_page and login_page.ok, "Native login form unavailable"
    # WordPress 6.9 wp_attempt_focus schedules focus/select after 200 ms.
    # Wait for the actual native focus before using Playwright's real fields:
    # otherwise that callback can redirect password input into the username.
    page.wait_for_function("""()=>{
        const login=document.getElementById('user_login');
        return !!login && document.activeElement?.id === (login.value ? 'user_pass' : 'user_login');
    }""", timeout=90000)
    username = os.environ["WP_TEST_USER"] if user is None else user
    secret = os.environ["WP_TEST_PASSWORD"] if password is None else password
    page.locator("#user_login").fill(username)
    page.locator("#user_pass").fill(secret)
    # Check both actual form values together, without logging credentials.
    assert page.evaluate("""([user,password])=>
        document.getElementById('user_login').value===user &&
        document.getElementById('user_pass').value===password""", [username, secret]), "Native login form input lost focus or changed before submission"
    with page.expect_response(
        lambda response: response.request.method == "POST"
        and urlsplit(response.url).path.endswith("/wp-login.php"),
        timeout=90000
    ) as submitted:
        page.locator("#wp-submit").click()
    response = submitted.value
    assert response.status in (302, 303), ("Native login did not redirect", response.status)
    try:
        page.wait_for_url(target, wait_until="domcontentloaded", timeout=90000)
        page.locator("#your-profile").wait_for(state="visible", timeout=90000)
    except Exception:
        print("Native login navigation failed", response.status, urlsplit(page.url).path, flush=True)
        raise
    assert any(cookie["name"].startswith("wordpress_logged_in_") for cookie in page.context.cookies([base + "/"])), "Native login session cookie missing"
    print("PASS authenticated native profile redirect", flush=True)


def global_styles_id(page):
    # WordPress's native theme REST relation associates the styles record with
    # the active theme. Never create an anonymous CLI Global Styles record.
    return page.evaluate("""async ()=>{
        const themes=await wp.apiFetch({path:'/wp/v2/themes?status=active'});
        if(themes.length!==1) throw Error('Expected exactly one active theme');
        const links=themes[0]._links?.['wp:user-global-styles'] ?? themes[0]._links?.['https://api.w.org/user-global-styles'];
        if(!links?.length) throw Error('Active theme has no Global Styles link');
        const data=await wp.apiFetch({url:links[0].href});
        if(!Number.isInteger(data.id)) throw Error('Missing active Global Styles ID');
        return data.id;
    }""")

def read_styles(page,record):
    return page.evaluate("id=>wp.apiFetch({path:'/wp/v2/global-styles/'+id+'?context=edit'})",record)

def save_styles(page,record,styles,settings=None):
    data={"styles":styles}
    if settings is not None:
        data["settings"]=settings
    saved=page.evaluate("([id,data])=>wp.apiFetch({path:'/wp/v2/global-styles/'+id,method:'POST',data})",[record,data])
    assert saved["id"]==record
    def includes(actual,expected):
        if isinstance(expected,dict):
            return isinstance(actual,dict) and all(k in actual and includes(actual[k],v) for k,v in expected.items())
        return actual==expected
    for key,value in data.items():
        assert includes(saved.get(key,{}),value),("native REST save mismatch",key,saved.get(key),value)
    return saved
