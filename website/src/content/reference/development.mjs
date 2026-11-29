import {iconGroups,icons,menuIcon,staticSparkline,profiles,configDetails,titleCase,framework,expressivePalettes,oklch,paletteRoles,section,example,snippet,drawerFallback,page,doc,componentDoc,notice,table,mono} from './authoring.mjs';
const groups=[];
const group=(title,pages)=>{groups.push({title,pages});return pages;};
group('Development',[
 doc('source','Source architecture','A small responsibility-based source tree.',[
  section('Repository layout','<p>The framework source, distribution outputs, tests, examples and website are separate. The website consumes generated CSS, never its own fork.</p>',[snippet('Structure','src/\n  reset/\n  tokens/\n  elements/\n  layouts/\n  styles/\n  palettes/\n  profiles/\n  effects/\n  preferences/\ndist/\nexamples/\ndocs/\ntests/\ntools/\nwebsite/','text')]),
  section('Contribution principles','<p>Keep native CSS, meaningful tokens, minimal optional patterns and low specificity. Public class and data attribute expansion requires an approved implementation need; the website adds no framework classes, attributes, elements or changes to CSS source.</p>')
 ]),
 doc('building','Building distributions','Development-only Node tooling assembles the CSS.',[
  section('Build commands','<p>From the repository root, install the two pinned parser dependencies and run the native packager. The consumer does not need this toolchain. CI installs dependencies and reproduces the committed output when framework sources change.</p>',[snippet('Terminal','npm --prefix tools install\nnpm --prefix tools run build','bash')]),
  section('Outputs','<p>The script assembles imports, scopes selectors and conservatively compacts formatting, without transpiling or rewriting CSS values. All generated stylesheets have manifest integrity records.</p>')
 ]),
 doc('testing','Testing','Reproducible release-candidate checks and explicit release gates.',[
  section('Browser checks','<p>From the repository root, install Playwright and browser binaries. The existing harness tests actual generated CSS and selected native interaction, configuration, scoping, preference and reflow cases.</p>',[snippet('Terminal','python -m pip install playwright\npython -m playwright install chromium firefox webkit\npython tests/release.py --browser chromium\npython tests/release.py --browser firefox\npython tests/release.py --browser webkit','bash')]),
  section('Recorded verification','<p>The recorded cross-engine core and website integration runs are available in <a href="https://github.com/UIBMS/UIBMSCSS/actions/workflows/validate.yml">current validation runs</a>. Each change is validated according to its scope. Passing automated suites does not establish a formal browser-version support policy or full accessibility conformance.</p>')
 ]),
 doc('performance','Performance','Measured distribution sizes and limited benchmark evidence.',[
  section('File sizes','<p>Actual byte and gzip counts come from the unchanged release manifest. No runtime JS is required by the CSS framework. Website interactions and documentation tooling are separate.</p>',[],{manifest:'main'}),
  section('Synthetic benchmark','<p>The recorded local 500-card theme switch and forced-layout workload had median times of 12.90ms (standard minified), 13.05ms (full minified), 25.15ms (scoped minified), and 25.85ms (scoped full minified). This is one local Chromium workload, not a general device benchmark or guarantee.</p>'),
  section('Design priorities','<p>Keep source and distribution small without artificial size budgets. Avoid unnecessary rules, mandatory JavaScript or repeated selectors. Measure actual workloads before introducing advanced rendering.</p>')
 ])
]);
export {groups};
