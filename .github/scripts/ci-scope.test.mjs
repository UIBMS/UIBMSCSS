import test from "node:test";
import assert from "node:assert/strict";
import {classify,gate,markdownLinks,serializeScope,wordpressValidation} from "./ci-scope.mjs";
const fixtures=[
  [
    [
      "extensions/wordpress/HANDOVER.md",
      "extensions/wordpress/WP-00-BASELINE.md",
      "extensions/wordpress/README.md",
      "extensions/wordpress/ROADMAP.md",
      "extensions/wordpress/ACCEPTANCE.md"
    ],
    [
      false,
      "none",
      false
    ]
  ],
  [
    [
      "docs/ARCHITECTURE.md",
      "README.md"
    ],
    [
      false,
      "none",
      false
    ]
  ],
  [
    [
      "extensions/wordpress/theme/appearance.php"
    ],
    [
      false,
      "none",
      true
    ]
  ],
  [
    [
      "extensions/wordpress/theme/patterns/hero.php",
      "tests/wordpress-sections.py"
    ],
    [
      false,
      "none",
      true
    ]
  ],
  [
    [
      "tools/wordpress-geometry.test.cjs"
    ],
    [
      false,
      "none",
      true
    ]
  ],
  [
    [
      "website/public/assets/auth-demo.css"
    ],
    [
      false,
      "standalone",
      false
    ]
  ],
  [
    [
      "website/src/content/blog-demo.mjs",
      "website/src/pages/index.astro"
    ],
    [
      false,
      "full",
      false
    ]
  ],
  [
    [
      "website/src/content/blog-demo.mjs",
      "extensions/wordpress/theme/functions.php"
    ],
    [
      false,
      "standalone",
      true
    ]
  ],
  [
    [
      "website/src/lib/config.mjs"
    ],
    [
      true,
      "full",
      true
    ]
  ],
  [
    [
      "src/elements/buttons.css"
    ],
    [
      true,
      "full",
      true
    ]
  ],
  [
    [
      "extensions/engines/components/navigation.css"
    ],
    [
      true,
      "full",
      true
    ]
  ],
  [
    [
      "tools/build.cjs"
    ],
    [
      true,
      "full",
      true
    ]
  ],
  [
    [
      "dist/manifest.json"
    ],
    [
      true,
      "full",
      true
    ]
  ],
  [
    [
      ".github/workflows/validate.yml"
    ],
    [
      true,
      "full",
      true
    ]
  ],
  [
    [
      "AGENTS.md"
    ],
    [
      true,
      "full",
      true
    ]
  ],
  [
    [
      "LICENSE"
    ],
    [
      true,
      "full",
      true
    ]
  ],
  [
    [
      "extensions/wordpress/theme/README.md"
    ],
    [
      false,
      "none",
      true
    ]
  ],
  [
    [
      "extensions/wordpress/UNKNOWN.md"
    ],
    [
      true,
      "full",
      true
    ]
  ],
  [
    [
      "docs/ARCHITECTURE.md",
      "src/tokens/geometry.css"
    ],
    [
      true,
      "full",
      true
    ]
  ],
  [
    [
      "docs/ARCHITECTURE.md",
      "unknown"
    ],
    [
      true,
      "full",
      true
    ]
  ],
  [
    [],
    [
      true,
      "full",
      true
    ]
  ],
  [
    [
      "README.md"
    ],
    [
      true,
      "full",
      true
    ],
    "schedule"
  ],
  [
    [
      "README.md"
    ],
    [
      true,
      "full",
      true
    ],
    "workflow_dispatch"
  ],
  [
    [
      "README.md"
    ],
    [
      true,
      "full",
      true
    ],
    "release"
  ]
];
for(const [paths,expected,event] of fixtures)test("impact "+JSON.stringify(paths)+" "+(event||"pull_request"),()=>{
  const r=classify(paths,event);assert.deepEqual([r.core,r.site_suite,r.wordpress],expected);
});
test("CI-002 focused tier is limited to reviewed isolated native features",()=>{
  for(const path of ["extensions/wordpress/theme/parts/header-centered.html","extensions/wordpress/theme/parts/footer-columns.html","extensions/wordpress/theme/templates/uibms-sidebar-dual.html","extensions/wordpress/theme/templates/archive.html","tests/wordpress_header.py","tests/wordpress_footer.py","tests/wordpress_templates.py","tests/wordpress_post_cards.py"]){
    const r=classify([path]);assert.equal(r.wordpress_suite,"focused");assert.equal(r.wordpress,true);assert.equal(r.core,false);
  }
  assert.equal(classify(["extensions/wordpress/theme/parts/header-split.html","extensions/wordpress/theme/templates/search.html","README.md"]).wordpress_suite,"focused");
  assert.equal(classify(["website/src/content/blog-demo.mjs","tests/wordpress_footer.py"]).wordpress_suite,"focused");
  for(const path of ["extensions/wordpress/theme/parts/header.html","extensions/wordpress/theme/parts/footer.html","extensions/wordpress/theme/parts/header-unknown.html","extensions/wordpress/theme/templates/index.html","extensions/wordpress/theme/templates/page.html","extensions/wordpress/theme/templates/new.html","extensions/wordpress/theme/patterns/post-card-classic.php","extensions/wordpress/theme/headers.php","extensions/wordpress/theme/functions.php","extensions/wordpress/theme/appearance.php","extensions/wordpress/theme/geometry-editor.js","extensions/wordpress/theme/theme.base.json","extensions/wordpress/layout.css","tests/wordpress-candidate.py","tests/wordpress_native.py","tests/wordpress-geometry-hierarchy.py","tests/wordpress-candidate-lifecycle.py","tools/wordpress-theme.cjs","tests/wordpress_unreviewed.py","src/elements/buttons.css",".github/scripts/ci-scope.mjs","unknown"]){
    assert.equal(classify([path]).wordpress_suite,"full",path);
    assert.equal(classify(["tests/wordpress_footer.py",path]).wordpress_suite,"full",path);
    assert.equal(classify([path,"tests/wordpress_footer.py"]).wordpress_suite,"full",path);
  }
  assert.equal(classify(["README.md"]).wordpress_suite,"none");
  assert.equal(classify(["website/src/pages/index.astro"]).wordpress_suite,"none");
  assert.equal(classify([]).wordpress_suite,"full");
  for(const event of ["schedule","workflow_dispatch","release","push"])assert.equal(classify(["tests/wordpress_footer.py"],event).wordpress_suite,"full",event);
});
const docs=serializeScope(classify(["README.md"]));
const all=serializeScope(classify([]));
const coreGood={scope:"success",build:"success",core:"success",site:"success"};
const wpGood={scope:"success",package:"success",wordpress:"success","reference-theme":"success"};
test("gate requires all selected results and explicit skipped unselected jobs",()=>{
  gate(docs,{scope:"success",build:"skipped",core:"skipped",site:"skipped"},"core");
  gate(docs,{scope:"success",package:"skipped",wordpress:"skipped","reference-theme":"skipped"},"wordpress");
  gate(all,coreGood,"core");gate(all,wpGood,"wordpress");
  const focused=serializeScope(classify(["tests/wordpress_footer.py"]));
  gate(focused,wpGood,"wordpress");
  for(const invalid of ["none","unknown","",undefined])assert.throws(()=>gate({...focused,wordpress_suite:invalid},wpGood,"wordpress"));
  assert.throws(()=>gate({...all,wordpress_suite:"focused"},wpGood,"wordpress"));
  assert.throws(()=>gate({...docs,wordpress_suite:"focused"},{scope:"success",package:"skipped",wordpress:"skipped","reference-theme":"skipped"},"wordpress"));
  for(const bad of ["skipped","failure","cancelled","",undefined])for(const job of ["scope","package","wordpress","reference-theme"])assert.throws(()=>gate(focused,{...wpGood,[job]:bad},"wordpress"));
  for(const bad of ["skipped","failure","cancelled","",undefined]){
    for(const job of ["scope","build","core","site"])assert.throws(()=>gate(all,{...coreGood,[job]:bad},"core"));
    for(const job of ["scope","package","wordpress","reference-theme"])assert.throws(()=>gate(all,{...wpGood,[job]:bad},"wordpress"));
  }
  assert.throws(()=>gate({},coreGood,"core"));
  assert.throws(()=>gate(docs,coreGood,"core"));
});
test("local links, not remote links or code examples",()=>{
  assert.deepEqual([...markdownLinks("See [a](../README.md#title), [b](<a b.md>), [web](https://example.com), [here](#title).\n```\n[example](missing.md)\n```\n`[code](fake.md)`\n![img](photo.png \"caption\")")],["../README.md","a b.md","photo.png"]);
});

test("CI-003 exact leaf selection, dependency union, full fallback and plan enforcement",()=>{
  const plan=paths=>classify(paths);
  assert.deepEqual(plan(["tests/wordpress_single_posts.py"]).wordpress_features,["single_posts"]);
  assert.deepEqual(plan(["tests/wordpress_configuration_transfer.py"]).wordpress_features,["configuration_transfer"]);
  assert.ok(plan(["tests/wordpress_configuration_transfer.py"]).wordpress_regressions.includes("appearance"));
  assert.equal(plan(["tests/wordpress_configuration_transfer.py"]).wordpress_lifecycle,false);
  const transfer=plan(["extensions/wordpress/theme/configuration-transfer.php"]);
  assert.equal(transfer.wordpress_suite,"focused");
  assert.deepEqual(transfer.wordpress_features,["block_configuration","native_extensions","configuration_transfer"]);
  assert.ok(transfer.wordpress_lifecycle);
  assert.ok(transfer.wordpress_regressions.includes("appearance"));
  assert.ok(!transfer.wordpress_features.includes("section_library")&&!transfer.wordpress_features.includes("archives"));
  assert.deepEqual(plan(["extensions/wordpress/theme/patterns/section-hero-split.php"]).wordpress_features,["section_library","page_library"]);
  assert.deepEqual(plan(["extensions/wordpress/theme/patterns/page-home-business.php"]).wordpress_features,["page_library"]);
  assert.equal(plan(["extensions/wordpress/theme/patterns/section-new-unreviewed.php"]).wordpress_suite,"full");
  assert.equal(plan(["extensions/wordpress/theme/patterns/page-new-unreviewed.php"]).wordpress_suite,"full");
  const pair=["tests/wordpress_footer.py","tests/wordpress_configuration_transfer.py"];
  assert.deepEqual(plan(pair),plan([...pair].reverse()));
  assert.deepEqual(plan(pair).wordpress_features,["footer","configuration_transfer"]);
  assert.deepEqual(plan([...pair,"extensions/wordpress/theme/appearance.php"]).wordpress_features,wordpressValidation.features);
  assert.deepEqual(plan([...pair,"src/tokens/geometry.css"]).wordpress_regressions,wordpressValidation.regressions);
  for(const event of ["schedule","workflow_dispatch","release"]){
    const p=classify(pair,event);
    assert.deepEqual(p.wordpress_features,wordpressValidation.features);
    assert.deepEqual(p.wordpress_regressions,wordpressValidation.regressions);
    assert.equal(p.wordpress_lifecycle,true);
  }
  for(const group of wordpressValidation.groups)for(const p of group.paths){
    assert.equal(plan([p]).wordpress_suite,"focused",p);
    assert.deepEqual(plan([p]).wordpress_features,group.features,p);
    assert.deepEqual(plan([p]).wordpress_regressions,group.regressions,p);
    assert.equal(plan([p]).wordpress_lifecycle,group.lifecycle,p);
  }
  const focused=serializeScope(plan(pair));
  for(const invalid of [
    {...focused,wordpress_features:"[]"},
    {...focused,wordpress_features:'["unknown"]'},
    {...focused,wordpress_features:'["footer","footer"]'},
    {...focused,wordpress_features:'["configuration_transfer","footer"]'},
    {...focused,wordpress_regressions:"[]"},
    {...focused,wordpress_lifecycle:""},
    {...all,wordpress_features:focused.wordpress_features},
    {...all,wordpress_lifecycle:"false"},
    {...docs,wordpress_features:focused.wordpress_features},
  ])assert.throws(()=>gate(invalid,invalid.wordpress==="true"?wpGood:{scope:"success",package:"skipped",wordpress:"skipped","reference-theme":"skipped"},"wordpress"));
});

// A milestone-only change must not take the documentation fast path.
test("WP-18 integration milestone requires the complete exact-candidate plan",()=>{
  const milestone="extensions/wordpress/WP-18-INTEGRATION.md";
  const full=classify([]);
  assert.deepEqual(classify([milestone]),full);
  assert.deepEqual(classify(["README.md","tests/wordpress_footer.py",milestone]),full);
  assert.deepEqual(classify([milestone,"tests/wordpress_footer.py"]),full);
  assert.deepEqual(full.wordpress_features,wordpressValidation.features);
  assert.deepEqual(full.wordpress_regressions,wordpressValidation.regressions);
  assert.equal(full.wordpress_lifecycle,true);
  assert.equal(full.core,true);
  assert.equal(full.site_suite,"full");
  assert.throws(()=>gate(serializeScope(full),{scope:"success",build:"skipped",core:"skipped",site:"skipped"},"core"));
  assert.throws(()=>gate(serializeScope(full),{scope:"success",package:"success",wordpress:"success","reference-theme":"skipped"},"wordpress"));
});

test("WP-19 candidate preparation requires comprehensive validation even for documentation alone",()=>{
  const milestone="extensions/wordpress/WP-19-RELEASE-CANDIDATE.md";
  const full=classify([]);
  assert.deepEqual(classify([milestone]),full);
  assert.deepEqual(classify(["README.md","tests/wordpress_footer.py",milestone]),full);
  assert.deepEqual(classify(["tools/wordpress-package.py"]),full);
  assert.throws(()=>gate(serializeScope(full),{scope:"success",build:"success",core:"success",site:"skipped"},"core"));
  assert.throws(()=>gate(serializeScope(full),{scope:"success",package:"failure",wordpress:"success","reference-theme":"success"},"wordpress"));
});
