// CI-001: conservative shared classifier; no dependencies.
import {execFileSync} from "node:child_process";
import {appendFileSync,existsSync,readFileSync} from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";

// CI-003: exact reviewed leaf paths and explicit dependency unions. Never
// treat a whole executable source directory or a new file as an isolated leaf.
export const wordpressValidation=JSON.parse(readFileSync(new URL("../ci/wordpress-validation.json",import.meta.url),"utf8"));
const allFeatures=wordpressValidation.features,allRegressions=wordpressValidation.regressions;
const reviewed=new Map();
function orderedSubset(values,universe){
  return Array.isArray(values)&&new Set(values).size===values.length&&
    values.every(x=>typeof x==="string"&&universe.includes(x))&&
    JSON.stringify(values)===JSON.stringify(universe.filter(x=>values.includes(x)));
}
if(wordpressValidation.version!==1||!orderedSubset(allFeatures,allFeatures)||!allFeatures.length||
   !orderedSubset(allRegressions,allRegressions)||!allRegressions.length)throw Error("Invalid WordPress validation registry");
for(const group of wordpressValidation.groups){
  if(!group.paths.length||!group.features.length||!group.regressions.length||
     !orderedSubset(group.features,allFeatures)||!orderedSubset(group.regressions,allRegressions)||
     typeof group.lifecycle!=="boolean")throw Error("Invalid reviewed dependency group "+group.name);
  for(const p of group.paths){
    if(typeof p!=="string"||reviewed.has(p))throw Error("Duplicate or invalid dependency path "+p);
    reviewed.set(p,group);
  }
}
function emptyPlan(){return {wordpress_features:[],wordpress_regressions:[],wordpress_lifecycle:false}}
function fullPlan(){return {wordpress_features:[...allFeatures],wordpress_regressions:[...allRegressions],wordpress_lifecycle:true}}
function fullScope(){return {core:true,site_suite:"full",wordpress:true,wordpress_suite:"full",...fullPlan()}}
export function classify(paths,event="pull_request"){
  // An explicit integration milestone is a full qualification request,
  // even when the candidate product itself is unchanged.
  if(event!=="pull_request"||!paths.length||paths.some(p=>p==="extensions/wordpress/WP-18-INTEGRATION.md"||p==="extensions/wordpress/WP-19-RELEASE-CANDIDATE.md"))return fullScope();
  const r={core:false,site_suite:"none",wordpress:false,wordpress_suite:"none",...emptyPlan()};
  const features=new Set(),regressions=new Set();
  for(const p of paths){
    if(/^(?:README\.md|website\/README\.md|docs\/[^/]+\.md|extensions\/wordpress\/(?:README|ROADMAP|ACCEPTANCE|HANDOVER|WP-\d+[A-Z]?(?:-[A-Z0-9-]+)?)\.md)$/.test(p))continue;
    if(/^extensions\/wordpress\/(?:theme\/.+|layout\.css|catalogue\.json|coverage\.json|geometry-ownership\.json)$/.test(p)||/^tools\/wordpress(?:-[a-z0-9-]+(?:\.test)?)?\.cjs$/.test(p)||/^tests\/wordpress(?:[._-].+)?$/.test(p)||p==="examples/wordpress.html"){
      r.wordpress=true;
      const group=reviewed.get(p);
      if(!group)r.wordpress_suite="full";
      else{
        if(r.wordpress_suite==="none")r.wordpress_suite="focused";
        for(const name of group.features)features.add(name);
        for(const name of group.regressions)regressions.add(name);
        r.wordpress_lifecycle||=group.lifecycle;
      }
      continue;
    }
    if(/^website\/(?:public\/assets\/(?:auth-demo|blog-demo|table-demo)\.[^/]+|src\/content\/(?:auth-demos|blog-demo|table-demo)\.mjs)$/.test(p)){if(r.site_suite==="none")r.site_suite="standalone";continue;}
    if(/^website\/(?:public|src\/(?:content|components|layouts|pages)|tests)\/.+$/.test(p)){r.site_suite="full";continue;}
    return fullScope();
  }
  if(r.wordpress_suite==="full")Object.assign(r,fullPlan());
  else if(r.wordpress_suite==="focused"){
    r.wordpress_features=allFeatures.filter(x=>features.has(x));
    r.wordpress_regressions=allRegressions.filter(x=>regressions.has(x));
  }
  return r;
}
export function serializeScope(scope){
  return Object.fromEntries(Object.entries(scope).map(([k,v])=>[k,Array.isArray(v)?JSON.stringify(v):String(v)]));
}
function verifyWordPressPlan(scope){
  let features,regressions;
  try{features=JSON.parse(scope.wordpress_features);regressions=JSON.parse(scope.wordpress_regressions);}
  catch{throw Error("Missing or invalid WordPress feature selection");}
  if(!orderedSubset(features,allFeatures)||!orderedSubset(regressions,allRegressions)||
     !["true","false"].includes(scope.wordpress_lifecycle))throw Error("Invalid WordPress dependency selection");
  if(scope.wordpress_suite==="none"&&(features.length||regressions.length||scope.wordpress_lifecycle!=="false"))throw Error("Unselected WordPress scope has an executable plan");
  if(scope.wordpress_suite==="focused"&&(!features.length||!regressions.length))throw Error("Focused validation must execute actual affected suites");
  if(scope.wordpress_suite==="full"&&(features.length!==allFeatures.length||regressions.length!==allRegressions.length||scope.wordpress_lifecycle!=="true"))throw Error("Full validation missing mandatory assertions");
}

export function gate(scope,results,workflow){
  if(results.scope!=="success")throw Error("Impact classification failed or was cancelled");
  if(!["true","false"].includes(scope.core)||!["true","false"].includes(scope.wordpress)||!["none","standalone","full"].includes(scope.site_suite))throw Error("Missing or invalid impact outputs");
  let required;
  if(workflow==="core")required={build:scope.core==="true"||scope.site_suite!=="none",core:scope.core==="true",site:scope.site_suite!=="none"};
  else if(workflow==="wordpress"){
    if(!["none","focused","full"].includes(scope.wordpress_suite)||(scope.wordpress==="true")!==(scope.wordpress_suite!=="none")||((scope.core==="true")&&scope.wordpress==="true"&&scope.wordpress_suite!=="full"))throw Error("Missing or inconsistent WordPress validation tier");
    verifyWordPressPlan(scope);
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
function currentSelection(){
  const event=process.env.GITHUB_EVENT_NAME||"workflow_dispatch";
  let files=[],selected;
  try{files=event==="pull_request"?pullRequestChanges():[];selected=classify(files,event);}
  catch(error){console.warn("Classification unavailable; full validation:",error.message);selected=classify([],"workflow_dispatch");}
  return {event,files,selected};
}
function main(){
  if(process.argv[2]==="gate"){
    const needs=JSON.parse(process.env.CI_RESULTS||"{}");
    const results=Object.fromEntries(Object.entries(needs).map(([name,value])=>[name,value.result]));
    const scope={core:process.env.CI_CORE,wordpress:process.env.CI_WORDPRESS,site_suite:process.env.CI_SITE_SUITE,wordpress_suite:process.env.CI_WORDPRESS_SUITE,
      wordpress_features:process.env.CI_WORDPRESS_FEATURES,wordpress_regressions:process.env.CI_WORDPRESS_REGRESSIONS,wordpress_lifecycle:process.env.CI_WORDPRESS_LIFECYCLE};
    // Recompute the same conservative plan from the actual checked-out
    // integration commit. A successful but mismatched scope cannot merge.
    const expected=serializeScope(currentSelection().selected);
    const keys=process.argv[3]==="wordpress"?Object.keys(expected):["core","wordpress","site_suite"];
    for(const key of keys)if(scope[key]!==expected[key])throw Error("Scope mismatch for "+key);
    const selected=gate(scope,results,process.argv[3]);
    console.log("CI-001 gate passed",JSON.stringify(selected));
    if(process.env.GITHUB_STEP_SUMMARY)appendFileSync(process.env.GITHUB_STEP_SUMMARY,"CI-001 gate passed: "+JSON.stringify(selected)+"\n");
    return;
  }
  const {event,files,selected}=currentSelection();
  if(event==="pull_request"&&files.length&&!selected.core&&!selected.wordpress&&selected.site_suite==="none")checkDocumentation(files);
  const values={...serializeScope(selected),site_browsers:JSON.stringify(selected.site_suite==="full"?["chromium","webkit"]:["chromium"]),
    ci_qualification:String(event==="pull_request"&&files.some(p=>p.startsWith(".github/")||p==="tests/wordpress-candidate.py"))};
  console.log("CI-001 selection",JSON.stringify(values),JSON.stringify(files));
  if(!process.env.GITHUB_OUTPUT)throw Error("GITHUB_OUTPUT is required");
  appendFileSync(process.env.GITHUB_OUTPUT,Object.entries(values).map(([key,value])=>key+"="+value).join("\n")+"\n");
  if(process.env.GITHUB_STEP_SUMMARY)appendFileSync(process.env.GITHUB_STEP_SUMMARY,"## CI-001 selected validation\n\n"+Object.entries(values).map(([key,value])=>"- "+key+": "+value).join("\n")+"\n");
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))main();
