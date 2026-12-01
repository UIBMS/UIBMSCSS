// CI-001: conservative shared classifier; no dependencies.
import {execFileSync} from "node:child_process";
import {appendFileSync,existsSync,readFileSync} from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";

// CI-002: only reviewed leaf compositions and isolated feature test modules
// may select the focused tier. Default/shared templates, executable theme
// sources, styling, packaging, generic test helpers and unknown paths are full.
const focusedWordPressPath = /^(?:extensions\/wordpress\/theme\/(?:parts\/(?:header-(?:centered|split|multilevel|vertical|minimal)|footer-(?:centered|columns))\.html|templates\/(?:home|archive|search|uibms-(?:canvas|sections|full-width|sidebar-start|sidebar-end|sidebar-dual))\.html)|tests\/wordpress_(?:header|footer|templates|post_cards)\.py)$/;

export function classify(paths,event="pull_request"){
  const full={core:true,site_suite:"full",wordpress:true,wordpress_suite:"full"};
  if(event!=="pull_request"||!paths.length)return full;
  const r={core:false,site_suite:"none",wordpress:false,wordpress_suite:"none"};
  for(const p of paths){
    if(/^(?:README\.md|website\/README\.md|docs\/[^/]+\.md|extensions\/wordpress\/(?:README|ROADMAP|ACCEPTANCE|HANDOVER|WP-\d+[A-Z]?(?:-[A-Z0-9-]+)?)\.md)$/.test(p))continue;
    if(/^extensions\/wordpress\/(?:theme\/.+|layout\.css|catalogue\.json|coverage\.json|geometry-ownership\.json)$/.test(p)||/^tools\/wordpress(?:-[a-z0-9-]+(?:\.test)?)?\.cjs$/.test(p)||/^tests\/wordpress(?:[._-].+)?$/.test(p)||p==="examples/wordpress.html"){r.wordpress=true;if(!focusedWordPressPath.test(p))r.wordpress_suite="full";else if(r.wordpress_suite==="none")r.wordpress_suite="focused";continue;}
    if(/^website\/(?:public\/assets\/(?:auth-demo|blog-demo|table-demo)\.[^/]+|src\/content\/(?:auth-demos|blog-demo|table-demo)\.mjs)$/.test(p)){if(r.site_suite==="none")r.site_suite="standalone";continue;}
    if(/^website\/(?:public|src\/(?:content|components|layouts|pages)|tests)\/.+$/.test(p)){r.site_suite="full";continue;}
    return full;
  }
  return r;
}

export function gate(scope,results,workflow){
  if(results.scope!=="success")throw Error("Impact classification failed or was cancelled");
  if(!["true","false"].includes(scope.core)||!["true","false"].includes(scope.wordpress)||!["none","standalone","full"].includes(scope.site_suite))throw Error("Missing or invalid impact outputs");
  let required;
  if(workflow==="core")required={build:scope.core==="true"||scope.site_suite!=="none",core:scope.core==="true",site:scope.site_suite!=="none"};
  else if(workflow==="wordpress"){
    if(!["none","focused","full"].includes(scope.wordpress_suite)||(scope.wordpress==="true")!==(scope.wordpress_suite!=="none")||((scope.core==="true")&&scope.wordpress==="true"&&scope.wordpress_suite!=="full"))throw Error("Missing or inconsistent WordPress validation tier");
    required={package:scope.wordpress==="true",wordpress:scope.wordpress==="true","reference-theme":scope.wordpress==="true"};
  }
  else throw Error("Unknown workflow");
  for(const [job,selected] of Object.entries(required))if(results[job]!==(selected?"success":"skipped"))throw Error(`${job}: expected ${selected?"success":"skipped"}, got ${results[job]}`);
  return required;
}

export function markdownLinks(content){
  const targets=new Set();let fence=null;
  for(const line of content.split(/\r?\n/)){
    const marker=line.match(/^\s{0,3}(`{3,}|~{3,})/);
    if(marker){if(!fence)fence=marker[1];else if(marker[1][0]===fence[0]&&marker[1].length>=fence.length)fence=null;continue;}
    if(fence)continue;
    for(const m of line.replace(/`+[^`]+`+/g,"").matchAll(/\]\((?:<([^>\r\n]+)>|([^\s()]+))(?:\s+"[^"]*")?\)/g)){
      const target=m[1]||m[2];
      if(!target||/^(?:#|\/\/|[a-z][a-z0-9+.-]*:)/i.test(target))continue;
      const clean=target.split(/[?#]/)[0];if(clean)targets.add(decodeURIComponent(clean));
    }
  }
  return targets;
}

function git(args,options={}){
  return execFileSync("git",args,{encoding:"utf8",maxBuffer:16*1024*1024,...options});
}
function pullRequestChanges(){
  const parents=git(["rev-list","--parents","-n","1","HEAD"]).trim().split(/\s+/);
  if(parents.length!==3)throw Error("Expected PR merge commit and two parents");
  // Include old and new paths for a rename, especially runtime-to-docs.
  return git(["diff","--name-only","--no-renames","-z","HEAD^1","HEAD"]).split("\0").filter(Boolean);
}
function checkDocumentation(files){
  // Markdown hard breaks legitimately contain trailing spaces.
  git(["-c","core.whitespace=-blank-at-eol","diff","--check","HEAD^1","HEAD"]);
  for(const name of files){
    if(!existsSync(name))continue;
    const content=new TextDecoder("utf-8",{fatal:true}).decode(readFileSync(name));
    if(content.includes("\0"))throw Error("NUL in "+name);
    let previous="";
    try{previous=git(["show","HEAD^1:"+name],{stdio:["ignore","pipe","ignore"]});}catch{/* new file */}
    const before=markdownLinks(previous);
    for(const link of markdownLinks(content)){
      if(before.has(link))continue;
      const target=link.startsWith("/")?path.resolve("."+link):path.resolve(path.dirname(name),link);
      const root=path.resolve(".");
      if(target!==root&&!target.startsWith(root+path.sep))throw Error("Link escapes repository: "+name+" -> "+link);
      if(!existsSync(target))throw Error("New local link target not found: "+name+" -> "+link);
    }
  }
}
function main(){
  if(process.argv[2]==="gate"){
    const needs=JSON.parse(process.env.CI_RESULTS||"{}");
    const results=Object.fromEntries(Object.entries(needs).map(([name,value])=>[name,value.result]));
    const scope={core:process.env.CI_CORE,wordpress:process.env.CI_WORDPRESS,site_suite:process.env.CI_SITE_SUITE,wordpress_suite:process.env.CI_WORDPRESS_SUITE};
    const selected=gate(scope,results,process.argv[3]);
    console.log("CI-001 gate passed",JSON.stringify(selected));
    if(process.env.GITHUB_STEP_SUMMARY)appendFileSync(process.env.GITHUB_STEP_SUMMARY,"CI-001 gate passed: "+JSON.stringify(selected)+"\n");
    return;
  }
  const event=process.env.GITHUB_EVENT_NAME||"workflow_dispatch";
  let files=[],selected;
  try{files=event==="pull_request"?pullRequestChanges():[];selected=classify(files,event);}
  catch(error){console.warn("Classification unavailable; full validation:",error.message);selected=classify([],"workflow_dispatch");}
  if(event==="pull_request"&&files.length&&!selected.core&&!selected.wordpress&&selected.site_suite==="none")checkDocumentation(files);
  const values={...selected,site_browsers:JSON.stringify(selected.site_suite==="full"?["chromium","webkit"]:["chromium"])};
  console.log("CI-001 selection",JSON.stringify(values),JSON.stringify(files));
  if(!process.env.GITHUB_OUTPUT)throw Error("GITHUB_OUTPUT is required");
  appendFileSync(process.env.GITHUB_OUTPUT,Object.entries(values).map(([key,value])=>key+"="+value).join("\n")+"\n");
  if(process.env.GITHUB_STEP_SUMMARY)appendFileSync(process.env.GITHUB_STEP_SUMMARY,"## CI-001 selected validation\n\n"+Object.entries(values).map(([key,value])=>"- "+key+": "+value).join("\n")+"\n");
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))main();
