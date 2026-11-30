"""Native Global Styles test helpers for disposable WordPress installations."""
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
