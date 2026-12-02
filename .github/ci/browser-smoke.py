"""Launch real pinned engines, not just check whether packages exist."""
import argparse
import importlib.metadata
import pathlib
import subprocess
import sys
from playwright.sync_api import sync_playwright

parser=argparse.ArgumentParser()
parser.add_argument("--browser", choices=("chromium","firefox","webkit","all"), default="all")
args=parser.parse_args()
assert sys.version_info[:2]==(3,12),sys.version
assert importlib.metadata.version("playwright")=="1.65.2"
assert subprocess.check_output(["node","--version"],text=True).strip()=="v22.16.0"
subprocess.run(["php","-r",'if(PHP_MAJOR_VERSION!==8||PHP_MINOR_VERSION!==3||!extension_loaded("mysqli")||!extension_loaded("mbstring")||!extension_loaded("gd"))exit(1); echo PHP_VERSION,PHP_EOL;'],check=True)
cli="/opt/uibms-ci/wp-cli.phar"
assert subprocess.check_output(["php",cli,"cli","version"],text=True).strip()=="WP-CLI 2.12.0"
assert subprocess.check_output(["php",cli,"core","version","--path=/opt/uibms-wordpress"],text=True).strip()=="6.9"
assert not pathlib.Path("/opt/uibms-wordpress/wp-config.php").exists()
with sync_playwright() as p:
    for engine in ("chromium","firefox","webkit") if args.browser=="all" else (args.browser,):
        with getattr(p,engine).launch() as browser:
            page=browser.new_page()
            page.set_content('<main style="width:calc(10px * 3);color:oklch(0.5 0.1 200)">UIBMS</main>')
            assert page.locator("main").text_content()=="UIBMS"
            assert page.locator("main").evaluate("e=>e.getBoundingClientRect().width")==30
            assert page.evaluate("()=>CSS.supports('color','oklch(0.5 0.1 200)')")
            print("PASS reusable browser environment",engine,browser.version,flush=True)
