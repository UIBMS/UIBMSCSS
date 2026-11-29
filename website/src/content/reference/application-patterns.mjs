import {iconGroups,icons,menuIcon,staticSparkline,profiles,configDetails,titleCase,framework,expressivePalettes,oklch,paletteRoles,section,example,snippet,drawerFallback,page,doc,componentDoc,notice,table,mono} from './authoring.mjs';
const groups=[];
const group=(title,pages)=>{groups.push({title,pages});return pages;};
group('Dashboard',[
 doc("dashboard","Dashboard overview","Start with semantic HTML and add responsive dashboard components as needed.",[
  section('Start with native HTML','<p>Use a header for the heading, a navigation landmark for workspace links, and a section for the dashboard content. The core styles these elements directly. This example is embedded in the documentation page. In a standalone dashboard, put its primary content in the page’s main element.</p>',[
    example('Native dashboard structure',`<header>
  <h4>Project workspace</h4>
  <nav aria-label="Workspace sections">
    <a href="#native-dashboard-overview">Overview</a>
    <a href="#native-dashboard-projects">Projects</a>
  </nav>
</header>
<section id="native-dashboard-overview">
  <h5>Overview</h5>
  <dl>
    <dt>Active projects</dt>
    <dd>12</dd>
  </dl>
</section>
<section id="native-dashboard-projects">
  <h5>Projects</h5>
  <ul>
    <li>Website refresh</li>
    <li>Documentation review</li>
  </ul>
</section>`)
  ]),
  {
    "title": "Add the responsive shell",
    "body": "<p><a data-site-primary href=\"{{base}}demos/admin/\">Launch the complete administration dashboard</a> · <a href=\"{{base}}demos/\">All standalone demos</a></p><p>Use the optional App Shell for a responsive sidebar and an independently scrolling workspace. Use one app-shell class around a native header, nav and main. This embedded example uses a labelled section as its workspace because the documentation page already has a main element. Load only the component styles your dashboard uses. The list below includes the dependencies of the complete interactive example.</p>",
    "examples": [
      {
        "label": "Load the dashboard styles",
        "code": "<link rel=\"stylesheet\" href=\"engines/dashboard/app-shell.css\">\n<link rel=\"stylesheet\" href=\"engines/dashboard/sidebar.css\">\n<link rel=\"stylesheet\" href=\"engines/dashboard/topbar.css\">\n<link rel=\"stylesheet\" href=\"engines/dashboard/page-header.css\">\n<link rel=\"stylesheet\" href=\"engines/dashboard/split-workspace.css\">\n<link rel=\"stylesheet\" href=\"engines/dashboard/metrics.css\">\n<link rel=\"stylesheet\" href=\"engines/dashboard/widget-grid.css\">\n<link rel=\"stylesheet\" href=\"engines/dashboard/sparkline.css\">\n<link rel=\"stylesheet\" href=\"engines/dashboard/progress-ring.css\">\n<link rel=\"stylesheet\" href=\"engines/dashboard/quick-actions.css\">\n<link rel=\"stylesheet\" href=\"engines/components/dropdown.css\">\n<link rel=\"stylesheet\" href=\"engines/components/command.css\">\n<link rel=\"stylesheet\" href=\"engines/components/drawer.css\">",
        "lang": "html"
      }
    ]
  },
  {
    "title": "Full interactive example",
    "body": "<p>Resize the viewport or collapse navigation. Desktop uses an icon rail; compact mode opens a native navigation drawer. The sidebar and workspace scroll independently. In Projects, a wide split workspace resizes by pointer or keyboard, then stacks on narrow screens. Change the site Appearance configuration to explore the inherited theme and material.</p>",
    "examples": [
      {
        "label": "Administration workspace with the optional shell",
        "html": "<div class=\"app-shell\" id=\"dashboard-demo-shell\" style=\"--dashboard-height:min(44rem,82dvh)\">\n  <header>\n    <div>\n      <button class=\"sidebar-toggle\" type=\"button\" aria-label=\"Toggle navigation\" aria-controls=\"dash-sidebar\" aria-expanded=\"true\">☰</button>\n      <button class=\"sidebar-drawer-toggle\" type=\"button\" aria-label=\"Open navigation drawer\" commandfor=\"dash-sidebar-drawer\" command=\"show-modal\" aria-haspopup=\"dialog\" aria-controls=\"dash-sidebar-drawer\">☰</button>\n      <strong>Studio / Admin</strong>\n    </div>\n    <div>\n      <button type=\"button\" commandfor=\"dash-commands\" command=\"show-modal\" aria-haspopup=\"dialog\">Search</button>\n      <button type=\"button\" id=\"dash-user\" popovertarget=\"dash-user-menu\" aria-haspopup=\"menu\" aria-expanded=\"false\">Account ▾</button>\n      <div class=\"dropdown\" id=\"dash-user-menu\" role=\"menu\" popover=\"auto\" aria-labelledby=\"dash-user\" tabindex=\"-1\">\n        <a role=\"menuitem\" href=\"#dash-settings\">Workspace settings</a>\n        <a role=\"menuitem\" href=\"{{base}}docs/components/\">Component library</a>\n      </div>\n    </div>\n  </header>\n  <dialog class=\"drawer drawer-start dashboard-nav-drawer\" id=\"dash-sidebar-drawer\" aria-labelledby=\"dash-sidebar-drawer-title\" closedby=\"any\">\n    <header class=\"cluster\"><h3 id=\"dash-sidebar-drawer-title\">Navigation</h3><form method=\"dialog\"><button type=\"submit\" autofocus aria-label=\"Close navigation\">×</button></form></header>\n  </dialog>\n  <nav id=\"dash-sidebar\" aria-label=\"Dashboard navigation\">\n      <ul>\n        <li><a href=\"#dash-overview\" aria-current=\"page\"><svg aria-hidden=\"true\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M3 10l9-7 9 7v10H3z M9 20v-6h6v6\"></path></svg><span>Overview</span></a></li>\n        <li><details open><summary><svg aria-hidden=\"true\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M4 4h6v6H4z M14 4h6v6h-6z M4 14h6v6H4z M14 14h6v6h-6z\"></path></svg><span>Management</span></summary><ul>\n          <li><a href=\"#dash-projects\"><svg aria-hidden=\"true\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M3 7h7l2 3h9v10H3z M3 7V4h7l2 3h9v3\"></path></svg><span>Projects</span></a></li>\n          <li><a href=\"#dash-reports\"><svg aria-hidden=\"true\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M4 20V4 M4 20h16 M8 16v-4 M12 16V8 M16 16V5\"></path></svg><span>Reports</span></a></li>\n        </ul></details></li>\n        <li><a href=\"#dash-settings\"><svg aria-hidden=\"true\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M4 7h16 M4 12h16 M4 17h16 M8 5v4 M16 10v4 M10 15v4\"></path></svg><span>Settings</span></a></li>\n      </ul>\n    </nav>\n  <section id=\"dash-workspace\" aria-label=\"Administration workspace\" tabindex=\"0\">\n    <section class=\"stack\" id=\"dash-overview\" tabindex=\"-1\">\n      <header class=\"dashboard-page-header\">\n        <div><nav aria-label=\"Location\"><ol><li><a href=\"#dash-overview\">Workspace</a></li><li aria-current=\"page\">Overview</li></ol></nav>\n          <h3>Overview</h3><p>Welcome to your workspace.</p>\n        </div>\n        <div><a href=\"#dash-projects\">View projects</a></div>\n      </header>\n      <div class=\"grid widget-grid\" style=\"--dashboard-widget-min:12rem\">\n  <dl class=\"card stack metric-card\">\n  <dt>Active projects</dt>\n  <dd><strong>24</strong>\n  <span data-tone=\"info\">6 awaiting review</span>\n  <figure class=\"sparkline\">\n"+staticSparkline("Project activity values", [12, 16, 14, 19, 20, 22, 24], "Seven observations of active projects.")+"</dd>\n</dl>\n  <dl class=\"card stack metric-card\">\n  <dt>Open tasks</dt>\n  <dd><strong>18</strong>\n  <span data-tone=\"warning\">4 due this week</span></dd>\n</dl>\n  <dl class=\"card stack metric-card\"><dt>Project completion</dt><dd><div class=\"progress-ring\">\n  <progress value=\"28\" max=\"36\" aria-label=\"Completed projects\">28 / 36</progress>\n</div><small>28 of 36 projects</small></dd></dl>\n  <article class=\"panel stack\"><h4>Quick actions</h4><nav class=\"cluster quick-actions\" aria-label=\"Workspace quick actions\">\n  <a href=\"#dash-projects\">Open projects</a>\n  <a href=\"#dash-reports\">Open reports</a>\n  <a href=\"#dash-settings\">Settings</a>\n</nav></article>\n</div>\n      <article class=\"panel stack\">\n        <h4>Recent activity</h4>\n        <p>Website redesign — review completed.</p><p>Quarterly report — draft available.</p>\n        <a href=\"#dash-reports\">Open reports</a>\n      </article>\n    </section>\n    <section class=\"stack\" id=\"dash-projects\" tabindex=\"-1\">\n      <header class=\"dashboard-page-header\"><div><nav aria-label=\"Location\"><ol><li><a href=\"#dash-overview\">Workspace</a></li><li aria-current=\"page\">Projects</li></ol></nav><h3>Projects</h3><p>Master-detail workspace</p></div></header>\n      <div class=\"split-workspace\" id=\"dash-project-split\">\n  <section class=\"panel stack\" id=\"dash-project-primary\" aria-label=\"Project list\">\n    <h4>Project list</h4>\n    <p>Website redesign</p><p>Customer portal</p><p>Quarterly review</p>\n  </section>\n  <div role=\"separator\" tabindex=\"-1\" aria-label=\"Resize project list\" aria-controls=\"dash-project-primary\" aria-orientation=\"vertical\"></div>\n  <section class=\"panel stack\" aria-label=\"Project detail\">\n    <h4>Website redesign</h4>\n    <p>Review the current milestone and prepare the next release.</p>\n    <label class=\"stack\">Project notes <textarea rows=\"3\">Prepare design review.</textarea></label>\n    <progress value=\"65\" max=\"100\" aria-label=\"Project completion\">65%</progress>\n  </section>\n</div>\n    </section>\n    <section class=\"stack\" id=\"dash-reports\" tabindex=\"-1\">\n      <header class=\"dashboard-page-header\"><div><nav aria-label=\"Location\"><ol><li><a href=\"#dash-overview\">Workspace</a></li><li aria-current=\"page\">Reports</li></ol></nav><h3>Reports</h3><p>Sample reporting workspace</p></div></header>\n      <article class=\"panel stack\"><h4>Quarterly overview</h4><p>Revenue and project milestones.</p><progress value=\"75\" max=\"100\" aria-label=\"Report progress\">75%</progress></article>\n      <article class=\"panel stack\"><h4>Operations</h4><p>Monthly activity summary.</p></article>\n    </section>\n    <section class=\"stack\" id=\"dash-settings\" tabindex=\"-1\">\n      <header class=\"dashboard-page-header\"><div><nav aria-label=\"Location\"><ol><li><a href=\"#dash-overview\">Workspace</a></li><li aria-current=\"page\">Settings</li></ol></nav><h3>Settings</h3><p>Local example only</p></div></header>\n      <section class=\"panel stack\"><label>Workspace name <input value=\"Studio\"></label><label><input type=\"checkbox\" checked> Receive updates</label></section>\n    </section>\n  </section>\n  <dialog class=\"command-palette\" id=\"dash-commands\" aria-labelledby=\"dash-commands-title\">\n    <div class=\"stack\">\n      <header class=\"cluster\"><h3 id=\"dash-commands-title\">Workspace commands</h3><form method=\"dialog\"><button type=\"submit\" aria-label=\"Close commands\">×</button></form></header>\n      <label class=\"stack\">Search commands <input type=\"search\" aria-controls=\"dash-command-results\" autofocus></label>\n      <p role=\"status\" aria-live=\"polite\">Available commands</p>\n      <ul id=\"dash-command-results\">\n        <li><a href=\"#dash-overview\">Open overview</a></li>\n        <li><a href=\"#dash-projects\">Open projects</a></li>\n        <li><a href=\"#dash-reports\">Open reports</a></li>\n        <li><a href=\"#dash-settings\">Open settings</a></li>\n      </ul>\n    </div>\n  </dialog>\n</div>",
        "lang": "html",
        "run": "dashboard",
        "scripts": [
          {
            "lang": "javascript",
            "code": drawerFallback + "\nimport {mountProgressRing} from './engines/dashboard/progress-ring.mjs';\nimport {mountAppShell} from './engines/dashboard/app-shell.mjs';\nimport {mountSplitWorkspace} from './engines/dashboard/split-workspace.mjs';\nimport {mountDropdowns} from './engines/components/dropdown.mjs';\nimport {mountCommandPalette} from './engines/components/command.mjs';\nmountDropdowns(document);\nconst shell = document.querySelector('#dashboard-demo-shell');\nconst layout = mountAppShell(shell);\nconst workspace = shell.querySelector('#dash-workspace');\nconst views = [...workspace.querySelectorAll(':scope > section[id]')];\nconst links = [...shell.querySelectorAll('#dash-sidebar a[href]')];\nfunction showView(id, focus = false) {\n  const view = views.find(v => v.id === id);\n  if (!view) return false;\n  for (const v of views) v.hidden = v !== view;\n  for (const link of links) {\n    if (link.getAttribute('href') === '#' + id) link.setAttribute('aria-current', 'page');\n    else link.removeAttribute('aria-current');\n  }\n  if (layout.mode === 'compact') layout.setExpanded(false);\n  workspace.scrollTop = 0;\n  if (focus) view.focus({preventScroll:true});\n  return true;\n}\nshell.addEventListener('click', event => {\n  const link = event.target.closest('a[href^=\"#\"]');\n  if (!link || !shell.contains(link) || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;\n  const id = link.getAttribute('href').slice(1);\n  if (views.some(v => v.id === id)) {\n    event.preventDefault();\n    showView(id, true);\n  }\n});\nshowView('dash-overview');\nmountSplitWorkspace(shell.querySelector('.split-workspace'));\nmountCommandPalette(shell.querySelector('#dash-commands'));\nfor (const ring of shell.querySelectorAll('.progress-ring')) mountProgressRing(ring);"
          }
        ]
      }
    ]
  },
  {
    "title": "Component reference",
    "body": "<p>Individual references: <a href=\"{{base}}docs/app-shell/\">App Shell</a>, <a href=\"{{base}}docs/dashboard-sidebar/\">Sidebar</a>, <a href=\"{{base}}docs/topbar/\">Topbar</a>, <a href=\"{{base}}docs/page-header/\">Page Header</a> and <a href=\"{{base}}docs/split-workspace/\">Split Workspace</a>.</p><p>Widget references: <a href=\"{{base}}docs/kpi-cards/\">KPI cards</a>, <a href=\"{{base}}docs/statistic-cards/\">Statistic cards</a>, <a href=\"{{base}}docs/sparklines/\">Sparklines</a>, <a href=\"{{base}}docs/progress-rings/\">Progress rings</a>, <a href=\"{{base}}docs/widget-grid/\">Widget grid</a> and <a href=\"{{base}}docs/quick-actions/\">Quick actions</a>.</p>",
    "examples": []
  },
  {
    "title": "Loading and next steps",
    "body": "<p>Application layout and widget components can be adopted independently. The advanced table demo adds optional client-side data-table behavior; a general chart engine and dashboard designer remain future work. The core CSS and ordinary components remain independently usable.</p>",
    "examples": []
  }
],{stylesheets:["dashboard/app-shell.css","dashboard/sidebar.css","dashboard/topbar.css","dashboard/page-header.css","dashboard/split-workspace.css","dashboard/metrics.css","dashboard/widget-grid.css","dashboard/sparkline.css","dashboard/progress-ring.css","dashboard/quick-actions.css","components/dropdown.css","components/command.css","components/drawer.css"]}),
 doc("app-shell","App Shell","Container-responsive administration shell with independent scrolling.",[
  {
    "title": "Loading",
    "body": "<p>Load app-shell.css, sidebar.css and topbar.css. For new shells, place header, nav and main directly under .app-shell. An embedded workspace can use a labelled section. The older grid wrapper and explicit region classes remain supported. Its own inline size determines the layout, independently of the viewport. The optional controller manages only collapse/expand.</p>",
    "examples": [
      {
        "label": "Shell styles",
        "code": "<link rel=\"stylesheet\" href=\"engines/dashboard/app-shell.css\">\n<link rel=\"stylesheet\" href=\"engines/dashboard/sidebar.css\">\n<link rel=\"stylesheet\" href=\"engines/dashboard/topbar.css\">\n<link rel=\"stylesheet\" href=\"engines/components/drawer.css\">",
        "lang": "html"
      },
      {
        "label": "Native shell structure",
        "code": "<div class=\"app-shell\">\n  <header><h2>Project workspace</h2></header>\n  <nav aria-label=\"Workspace\">\n    <ul><li><a href=\"#projects\">Projects</a></li></ul>\n  </nav>\n  <main id=\"projects\"><h1>Projects</h1></main>\n</div>",
        "lang": "html"
      }
    ]
  },
  {
    "title": "Responsive shell",
    "body": "<p>Use the toggle to collapse the sidebar. At 42rem or more it becomes an icon rail; below that width the mobile button opens a native modal drawer. The same live sidebar is moved into the dialog and back, preserving nested groups and current links. Without the optional controller the navigation stays visible in-flow.</p>",
    "examples": [
      {
        "label": "Native responsive shell",
        "html": "<div class=\"app-shell\" style=\"--dashboard-height:24rem\">\n  <header><div>\n    <button class=\"sidebar-toggle\" type=\"button\" aria-label=\"Toggle navigation\" aria-controls=\"simple-shell-sidebar\" aria-expanded=\"true\">☰</button>\n      <button class=\"sidebar-drawer-toggle\" type=\"button\" aria-label=\"Open navigation drawer\" commandfor=\"simple-shell-sidebar-drawer\" command=\"show-modal\" aria-haspopup=\"dialog\" aria-controls=\"simple-shell-sidebar-drawer\">☰</button><strong>Workspace</strong>\n  </div><div><a href=\"{{base}}docs/dashboard/\">Full demo</a></div></header>\n  <dialog class=\"drawer drawer-start dashboard-nav-drawer\" id=\"simple-shell-sidebar-drawer\" aria-labelledby=\"simple-shell-sidebar-drawer-title\" closedby=\"any\">\n    <header class=\"cluster\"><h3 id=\"simple-shell-sidebar-drawer-title\">Navigation</h3><form method=\"dialog\"><button type=\"submit\" autofocus aria-label=\"Close navigation\">×</button></form></header>\n  </dialog>\n  <nav id=\"simple-shell-sidebar\" aria-label=\"Sample navigation\"><ul>\n      <li><a href=\"{{base}}docs/dashboard/\" aria-current=\"page\"><svg aria-hidden=\"true\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M3 10l9-7 9 7v10H3z M9 20v-6h6v6\"></path></svg><span>Dashboard</span></a></li>\n      <li><a href=\"{{base}}docs/components/\"><svg aria-hidden=\"true\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M4 4h6v6H4z M14 4h6v6h-6z M4 14h6v6H4z M14 14h6v6h-6z\"></path></svg><span>Components</span></a></li>\n      <li><a href=\"{{base}}docs/split-workspace/\"><svg aria-hidden=\"true\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M3 7h7l2 3h9v10H3z M3 7V4h7l2 3h9v3\"></path></svg><span>Workspace</span></a></li>\n    </ul></nav>\n  <section class=\"stack\" aria-label=\"Sample content\" tabindex=\"0\">\n    <h3>Workspace</h3><article class=\"panel\"><h4>Independent content</h4><p>The sidebar and main content scroll separately.</p></article>\n    <article class=\"panel\"><h4>Section 1</h4><p>Scrollable application content.</p></article>\n    <article class=\"panel\"><h4>Section 2</h4><p>Scrollable application content.</p></article>\n    <article class=\"panel\"><h4>Section 3</h4><p>Scrollable application content.</p></article>\n    <article class=\"panel\"><h4>Section 4</h4><p>Scrollable application content.</p></article>\n    <article class=\"panel\"><h4>Section 5</h4><p>Scrollable application content.</p></article>\n  </section>\n</div>",
        "lang": "html",
        "run": "dashboard",
        "scripts": [
          {
            "lang": "javascript",
            "code": drawerFallback + "\nimport {mountAppShell} from './engines/dashboard/app-shell.mjs';\nfor (const el of document.querySelectorAll('.app-shell')) mountAppShell(el);"
          }
        ]
      }
    ]
  },
  {
    "title": "Configuration and API",
    "body": "<p>mountAppShell(shell,{expanded:true,mobileExpanded:false}) exposes setExpanded(), refresh(), mode, expanded and destroy(). sidebarvisibilitychange reports state and mode. Provide a labelled toggle with aria-controls. The browser handles Escape and focus isolation for the mobile drawer. Resize to wide closes the active modal. Customize --dashboard-height, --dashboard-sidebar-width, --dashboard-rail-width, --dashboard-mobile-drawer-width and --dashboard-content-padding. Existing markup without an authored drawer keeps its legacy in-flow layout. A definite height enables separate scroll regions. No persistence or router is imposed.</p>",
    "examples": []
  }
],{stylesheets:["dashboard/app-shell.css","dashboard/sidebar.css","dashboard/topbar.css","components/drawer.css"]}),
 doc("dashboard-sidebar","Sidebar","Semantic, nested administration navigation.",[
  {
    "title": "Loading",
    "body": "<p>Load sidebar.css. Use nav.dashboard-sidebar standalone or a direct nav in .app-shell, with native lists, links and details/summary. aria-current marks the application-selected route. The optional App Shell can collapse text labels visually while retaining accessible names.</p>",
    "examples": [
      {
        "label": "Sidebar stylesheet",
        "code": "<link rel=\"stylesheet\" href=\"engines/dashboard/sidebar.css\">",
        "lang": "html"
      }
    ]
  },
  {
    "title": "Nested navigation",
    "body": "<p>Expand or collapse the Management group using the native details element. Links lead to actual documentation pages. The current link is illustrative; applications supply their own route state. Optional sidebar background/foreground tokens customize the surface.</p>",
    "examples": [
      {
        "label": "Sidebar navigation",
        "html": "<nav class=\"dashboard-sidebar\" style=\"max-inline-size:18rem\" aria-label=\"Example sidebar\">\n  <ul>\n    <li><a href=\"{{base}}docs/dashboard/\" aria-current=\"page\"><svg aria-hidden=\"true\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M3 10l9-7 9 7v10H3z M9 20v-6h6v6\"></path></svg><span>Dashboard</span></a></li>\n    <li><details open><summary><svg aria-hidden=\"true\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M4 4h6v6H4z M14 4h6v6h-6z M4 14h6v6H4z M14 14h6v6h-6z\"></path></svg><span>Management</span></summary><ul>\n      <li><a href=\"{{base}}docs/components/\"><svg aria-hidden=\"true\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M3 7h7l2 3h9v10H3z M3 7V4h7l2 3h9v3\"></path></svg><span>Components</span></a></li>\n      <li><a href=\"{{base}}docs/split-workspace/\"><svg aria-hidden=\"true\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M4 20V4 M4 20h16 M8 16v-4 M12 16V8 M16 16V5\"></path></svg><span>Workspace</span></a></li>\n    </ul></details></li>\n    <li><a href=\"{{base}}docs/page-header/\"><svg aria-hidden=\"true\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M4 7h16 M4 12h16 M4 17h16 M8 5v4 M16 10v4 M10 15v4\"></path></svg><span>Page settings</span></a></li>\n  </ul>\n</nav>",
        "lang": "html"
      }
    ]
  }
],{stylesheets:["dashboard/sidebar.css"]}),
 doc("topbar","Topbar","Responsive navigation, branding and application action groups.",[
  {
    "title": "Loading",
    "body": "<p>Load topbar.css. Use .dashboard-topbar on a header, with two direct div children for optional branding and action groups. Legacy explicit group classes remain supported. Groups wrap rather than overflowing. Add native controls or existing independently loadable components as necessary.</p>",
    "examples": [
      {
        "label": "Topbar stylesheet",
        "code": "<link rel=\"stylesheet\" href=\"engines/dashboard/topbar.css\">",
        "lang": "html"
      }
    ]
  },
  {
    "title": "Flexible groups",
    "body": "<p>This example keeps search and navigation semantic. The input is a visual structure example, not a connected search service. For real command search, see the complete dashboard demo.</p>",
    "examples": [
      {
        "label": "Topbar actions",
        "html": "<header class=\"dashboard-topbar\">\n  <div><strong>Studio / Admin</strong></div>\n  <div><label>Search <input type=\"search\" placeholder=\"Find a record\"></label><a href=\"{{base}}docs/command-palette/\">Commands</a><a href=\"{{base}}docs/dashboard/\">Dashboard</a></div>\n</header>",
        "lang": "html"
      }
    ]
  }
],{stylesheets:["dashboard/topbar.css"]}),
 doc("page-header","Page header","Contextual headings, breadcrumbs and responsive page actions.",[
  {
    "title": "Loading",
    "body": "<p>Load page-header.css. Use a native header.dashboard-page-header with a direct div containing the heading and description, followed by an optional second div containing actions. Breadcrumbs use a labelled nav with an ordered list, ordinary links and aria-current. No route generation or mandatory icon set.</p>",
    "examples": [
      {
        "label": "Page header stylesheet",
        "code": "<link rel=\"stylesheet\" href=\"engines/dashboard/page-header.css\">",
        "lang": "html"
      }
    ]
  },
  {
    "title": "Page identity",
    "body": "<p>Actions wrap when the available space is narrow. Headings and breadcrumb text retain the surrounding typography and palette.</p>",
    "examples": [
      {
        "label": "Page header with breadcrumbs",
        "html": "<header class=\"dashboard-page-header\">\n  <div>\n    <nav aria-label=\"Example location\"><ol><li><a href=\"{{base}}docs/dashboard/\">Workspace</a></li><li aria-current=\"page\">Projects</li></ol></nav>\n    <h3>Projects</h3><p>Manage your workspace records.</p>\n  </div>\n  <div><a href=\"{{base}}docs/chips/\">Filters</a><a href=\"{{base}}docs/split-workspace/\">Open workspace</a></div>\n</header>",
        "lang": "html"
      }
    ]
  }
],{stylesheets:["dashboard/page-header.css"]}),
 doc("split-workspace","Split workspace","Resizable two-pane layout with responsive stacking.",[
  {
    "title": "Loading",
    "body": "<p>Load split-workspace.css. Place two panes and a labelled role=separator handle directly inside .split-workspace; no additional grid wrapper is required. Import the optional controller to enable pointer capture, keyboard resize and ARIA values. Without JavaScript, the static layout remains readable and the handle is hidden.</p>",
    "examples": [
      {
        "label": "Split workspace stylesheet",
        "code": "<link rel=\"stylesheet\" href=\"engines/dashboard/split-workspace.css\">",
        "lang": "html"
      }
    ]
  },
  {
    "title": "Resizable panes",
    "body": "<p>Drag the divider or focus it and use Left/Right, Home and End. The controller clamps the ratio to the actual available width and respects RTL. Below 36rem, panes stack and the separator is hidden. Form state is preserved because pane contents are not recreated.</p>",
    "examples": [
      {
        "label": "Project master-detail",
        "html": "<div class=\"split-workspace\" id=\"standalone-project-split\">\n    <section class=\"panel stack\" id=\"standalone-project-primary\" aria-label=\"Project list\">\n      <h4>Project list</h4>\n      <p>Website redesign</p><p>Customer portal</p><p>Quarterly review</p>\n    </section>\n    <div role=\"separator\" tabindex=\"-1\" aria-label=\"Resize project list\" aria-controls=\"standalone-project-primary\" aria-orientation=\"vertical\"></div>\n    <section class=\"panel stack\" aria-label=\"Project detail\">\n      <h4>Website redesign</h4>\n      <p>Review the current milestone and prepare the next release.</p>\n      <label class=\"stack\">Project notes <textarea rows=\"3\">Prepare design review.</textarea></label>\n      <progress value=\"65\" max=\"100\" aria-label=\"Project completion\">65%</progress>\n    </section>\n</div>",
        "lang": "html",
        "run": "dashboard",
        "scripts": [
          {
            "lang": "javascript",
            "code": "import {mountSplitWorkspace} from './engines/dashboard/split-workspace.mjs';\nfor (const el of document.querySelectorAll('.split-workspace')) mountSplitWorkspace(el);"
          }
        ]
      }
    ]
  },
  {
    "title": "Configuration and API",
    "body": "<p>mountSplitWorkspace(root,{ratio:.42,minStart:160,minEnd:220,keyboardStep:.05}) exposes setRatio(), refresh(), ratio and destroy(). splitresize reports the applied ratio. --dashboard-split-ratio controls the initial proportion; --dashboard-split-gutter controls divider width. Minimum sizes are CSS pixels and adapt to the actual space. The component does not manage records or business state.</p>",
    "examples": []
  }
],{stylesheets:["dashboard/split-workspace.css"]}),
 doc("kpi-cards","KPI cards","Compose meaningful business metrics with existing surfaces and typography.",[
  {
    "title": "Loading",
    "body": "<p>The metric stylesheet adds metric-specific content styles, not a new card surface. Compose a native dl with the existing .card or .panel and .stack. The dt labels the metric and the dd holds its value and context. The application supplies and formats each value, comparison period and semantic direction. There is no KPI data store or hardcoded currency.</p>",
    "examples": [
      {
        "label": "Stylesheets",
        "code": "<link rel=\"stylesheet\" href=\"engines/dashboard/metrics.css\">\n<link rel=\"stylesheet\" href=\"engines/dashboard/widget-grid.css\">",
        "lang": "html"
      }
    ]
  },
  {
    "title": "Metric examples",
    "body": "<p>Values, periods and changes are authored content. Optional data-tone reuses semantic colour roles; include descriptive text rather than communicating success, warning or danger by colour alone.</p>",
    "examples": [
      {
        "label": "Business KPIs",
        "html": "<div class=\"grid widget-grid\">\n  <dl class=\"card stack metric-card\">\n  <dt>Revenue</dt>\n  <dd><strong>€48,250</strong>\n  <span data-tone=\"success\">+12.8% this month</span>\n  <small>Compared with the previous month</small></dd>\n</dl>\n  <dl class=\"card stack metric-card\">\n  <dt>Open tasks</dt>\n  <dd><strong>18</strong>\n  <span data-tone=\"warning\">4 due this week</span>\n  <small>All active projects</small></dd>\n</dl>\n  <dl class=\"card stack metric-card\">\n  <dt>Customers</dt>\n  <dd><strong>1,284</strong>\n  <span data-tone=\"info\">42 new this month</span></dd>\n</dl>\n</div>",
        "lang": "html"
      }
    ]
  },
  {
    "title": "Configuration",
    "body": "<p>Use --dashboard-metric-size to override the headline scale. The surface, spacing, border, radius and typography are inherited from core CSS. Reuse the same metric classes for statistic cards.</p>",
    "examples": []
  }
],{stylesheets:["dashboard/metrics.css","dashboard/widget-grid.css"]}),
 doc("statistic-cards","Statistic cards","Native progress, measurements and comparisons in existing cards.",[
  {
    "title": "Loading",
    "body": "<p>Use the same metrics.css as KPI cards. Native progress, meter, data and description-list semantics express actual measurements. No chart runtime is necessary for ordinary comparisons.</p>",
    "examples": [
      {
        "label": "Stylesheets",
        "code": "<link rel=\"stylesheet\" href=\"engines/dashboard/metrics.css\">\n<link rel=\"stylesheet\" href=\"engines/dashboard/widget-grid.css\">",
        "lang": "html"
      }
    ]
  },
  {
    "title": "Native measurements",
    "body": "<p>The values in this example are illustrative. Native progress and meter retain their labels and machine-readable values. A measurement is distinct from business interpretation; the application chooses its status and text.</p>",
    "examples": [
      {
        "label": "Operational statistics",
        "html": "<div class=\"grid widget-grid\">\n  <article class=\"panel stack metric-card\">\n    <small>Projects completed</small>\n    <strong>28 / 36</strong>\n    <progress value=\"28\" max=\"36\" aria-label=\"Projects completed\">28 of 36</progress>\n    <small>8 projects remaining</small>\n  </article>\n  <article class=\"panel stack metric-card\">\n    <small>Storage used</small>\n    <strong>81 GB</strong>\n    <meter min=\"0\" max=\"100\" value=\"81\" aria-label=\"Storage used in GB\">81 GB of 100 GB</meter>\n    <small>100 GB total capacity</small>\n  </article>\n  <article class=\"card stack metric-card\">\n    <small>Response time</small>\n    <strong>240 ms</strong>\n    <dl><dt>Previous period</dt><dd>310 ms</dd><dt>Target</dt><dd>300 ms</dd></dl>\n    <span data-tone=\"success\">70 ms faster</span>\n  </article>\n</div>",
        "lang": "html"
      }
    ]
  }
],{stylesheets:["dashboard/metrics.css","dashboard/widget-grid.css"]}),
 doc("sparklines","Sparklines","Small native SVG trends from application-supplied values.",[
  {
    "title": "Loading",
    "body": "<p>Load sparkline.css. Native SVG may be authored directly inside figure.sparkline without any child classes. For numeric data, the optional module reads a list of native data elements, derives SVG geometry and keeps the text description and expandable values accessible. It does not impose a chart library.</p>",
    "examples": [
      {
        "label": "Stylesheet and optional adapter",
        "code": "<link rel=\"stylesheet\" href=\"engines/dashboard/sparkline.css\">",
        "lang": "html"
      },
      {
        "label": "Mount the adapter",
        "code": "import {mountSparkline} from './engines/dashboard/sparkline.mjs';\nfor (const el of document.querySelectorAll('figure.sparkline:has(> svg:empty)')) mountSparkline(el);",
        "lang": "javascript"
      }
    ]
  },
  section('Static trend without JavaScript','<p>For a fixed series, author or generate SVG geometry before the page is delivered. Keep the actual data in native HTML and use a descriptive caption. Only dynamic, initially empty plots need the optional browser adapter.</p>',[
    example('Static trend (HTML and SVG only)',staticSparkline('Daily observations',[12,16,14,21,24],'Five observations, rising overall.'))
  ]),
  {
    "title": "Data-driven trend",
    "body": "<p>The geometry is computed from the finite numeric series; empty and constant series are supported. Negative and positive values use the same normalization. The mini-chart uses each series range, so slopes across differently scaled series are not directly comparable. The chart is decorative; the caption and actual observations convey the information.</p>",
    "examples": [
      {
        "label": "Trend examples",
        "html": "<div class=\"grid widget-grid\">\n  <article class=\"card stack metric-card\"><small>Weekly revenue</small>\n    <figure class=\"sparkline\" id=\"demo-revenue-trend\">\n  <svg aria-hidden=\"true\" viewBox=\"0 0 100 40\"></svg>\n  <figcaption>Seven daily observations, rising overall.</figcaption>\n  <details><summary>Daily revenue values</summary>\n    <ol>\n      <li><data value=\"18\">18</data></li>\n      <li><data value=\"24\">24</data></li>\n      <li><data value=\"20\">20</data></li>\n      <li><data value=\"31\">31</data></li>\n      <li><data value=\"28\">28</data></li>\n      <li><data value=\"36\">36</data></li>\n      <li><data value=\"42\">42</data></li>\n    </ol>\n  </details>\n</figure>\n  </article>\n  <article class=\"card stack metric-card\"><small>Stable service</small>\n    <figure class=\"sparkline\" id=\"demo-flat-trend\">\n  <svg aria-hidden=\"true\" viewBox=\"0 0 100 40\"></svg>\n  <figcaption>Five equal observations.</figcaption>\n  <details><summary>Latency values</summary>\n    <ol>\n      <li><data value=\"10\">10</data></li>\n      <li><data value=\"10\">10</data></li>\n      <li><data value=\"10\">10</data></li>\n      <li><data value=\"10\">10</data></li>\n      <li><data value=\"10\">10</data></li>\n    </ol>\n  </details>\n</figure>\n  </article>\n</div>",
        "lang": "html",
        "run": "dashboard",
        "scripts": [
          {
            "lang": "javascript",
            "code": "import {mountSparkline} from './engines/dashboard/sparkline.mjs';\nfor (const el of document.querySelectorAll('figure.sparkline:has(> svg:empty)')) mountSparkline(el);"
          }
        ]
      }
    ]
  },
  {
    "title": "Controller and tokens",
    "body": "<p>Fixed charts use a native SVG polyline with a caption and a list of values; they do not need the browser chart adapter. For values that change in the browser, mountSparkline(figure) expects an empty direct SVG and native data[value] elements in details > ol > li. refresh() recalculates geometry after changing the data; destroy() removes generated marks and restores SVG attributes. sparklinePoints(values,{width,height,padding}) is an independent pure helper. Override --dashboard-sparkline-height, --dashboard-sparkline-ink or --dashboard-chart-stroke as needed. No data is fetched.</p>",
    "examples": []
  }
],{stylesheets:["dashboard/metrics.css","dashboard/widget-grid.css","dashboard/sparkline.css"]}),
 doc("progress-rings","Progress rings","Decorative circular indicators driven by real native progress.",[
  {
    "title": "Loading",
    "body": "<p>Use a native progress element inside .progress-ring. Load progress-ring.css and optionally mountProgressRing. Without scripting the ordinary progress bar remains usable; indeterminate progress always retains its native presentation.</p>",
    "examples": [
      {
        "label": "Stylesheet",
        "code": "<link rel=\"stylesheet\" href=\"engines/dashboard/progress-ring.css\">",
        "lang": "html"
      },
      {
        "label": "Mount the adapter",
        "code": "import {mountProgressRing} from './engines/dashboard/progress-ring.mjs';\nfor (const el of document.querySelectorAll('.progress-ring')) mountProgressRing(el);",
        "lang": "javascript"
      }
    ]
  },
  {
    "title": "Native progress values",
    "body": "<p>Determinate native progress supplies the ring ratio and localized percentage. The SVG and value text are decorative, and native progress retains its accessible name and value. Changes to value or max update the ring automatically; no duplicate numeric configuration is needed.</p>",
    "examples": [
      {
        "label": "Progress and capacity",
        "html": "<div class=\"grid widget-grid\">\n  <article class=\"card stack metric-card\"><small>Project completion</small><div class=\"progress-ring\" id=\"demo-project-ring\">\n  <progress value=\"28\" max=\"36\" aria-label=\"Completed projects\">28 / 36</progress>\n</div><small>28 of 36 projects</small></article>\n  <article class=\"card stack metric-card\"><small>Storage allocation</small><div class=\"progress-ring\" id=\"demo-storage-ring\">\n  <progress value=\"81\" max=\"100\" aria-label=\"Storage allocation\">81 / 100</progress>\n</div><small>81 of 100 GB</small></article>\n  <article class=\"card stack metric-card\"><small>Waiting for response</small><div class=\"progress-ring\" id=\"demo-indeterminate-ring\"><progress aria-label=\"Waiting for response\"></progress></div><small>Indeterminate progress remains native</small></article>\n</div>",
        "lang": "html",
        "run": "dashboard",
        "scripts": [
          {
            "lang": "javascript",
            "code": "import {mountProgressRing} from './engines/dashboard/progress-ring.mjs';\nfor (const el of document.querySelectorAll('.progress-ring')) mountProgressRing(el);"
          }
        ]
      }
    ]
  },
  {
    "title": "Controller and tokens",
    "body": "<p>mountProgressRing(root,{format}) accepts an optional formatting function receiving the ratio. refresh() and destroy() manage lifecycle. Customize --dashboard-ring-size, --dashboard-ring-stroke, --dashboard-ring-ink and --dashboard-ring-value-size. The ring uses semantic roles and no animation library.</p>",
    "examples": []
  }
],{stylesheets:["dashboard/metrics.css","dashboard/widget-grid.css","dashboard/progress-ring.css"]}),
 doc("widget-grid","Widget grid","A configurable extension of the existing intrinsic grid.",[
  {
    "title": "Loading",
    "body": "<p>Keep the existing .grid class and add .widget-grid only to configure widget column sizing. The extension overrides column sizing and gap; it does not duplicate the core grid declaration or introduce a second layout engine.</p>",
    "examples": [
      {
        "label": "Stylesheet",
        "code": "<link rel=\"stylesheet\" href=\"engines/dashboard/widget-grid.css\">",
        "lang": "html"
      }
    ]
  },
  {
    "title": "Adaptive dashboard grid",
    "body": "<p>Widgets wrap according to their available container width. Set --dashboard-widget-min and --dashboard-widget-gap when the intrinsic defaults are not suitable. The example chooses a 12rem minimum locally; this is not a framework requirement.</p>",
    "examples": [
      {
        "label": "Responsive widget collection",
        "html": "<div class=\"grid widget-grid\" style=\"--dashboard-widget-min:12rem\">\n  <article class=\"card stack metric-card\">\n  <small>Active projects</small>\n  <strong>24</strong>\n  <small>6 awaiting review</small>\n</article>\n  <article class=\"card stack metric-card\">\n  <small>Open tasks</small>\n  <strong>18</strong>\n  <small>4 due this week</small>\n</article>\n  <article class=\"card stack metric-card\">\n  <small>Storage</small>\n  <strong>81%</strong>\n  <progress value=\"81\" max=\"100\" aria-label=\"Storage used\">81%</progress>\n</article>\n  <article class=\"panel stack\"><h3>Quick actions</h3><nav class=\"cluster quick-actions\" aria-label=\"Widget actions\">\n  <a href=\"{{base}}docs/dashboard/\">Open dashboard</a>\n  <a href=\"{{base}}docs/components/\">Components</a>\n</nav></article>\n</div>",
        "lang": "html"
      }
    ]
  },
  {
    "title": "Scope",
    "body": "<p>This batch provides responsive arrangement only. Dragging, saving and resizing individual widgets belong to the later optional dashboard designer. Ordinary .grid remains unchanged.</p>",
    "examples": []
  }
],{stylesheets:["dashboard/metrics.css","dashboard/widget-grid.css","dashboard/quick-actions.css"]}),
 doc("quick-actions","Quick actions","Native application links and buttons grouped using core layout.",[
  {
    "title": "Loading",
    "body": "<p>Use ordinary buttons or links inside the existing .cluster or .stack. The optional quick-actions class adds only wrapping and alignment for actions, preserving native control appearance and interaction behaviour. Supply application-owned links or button listeners.</p>",
    "examples": [
      {
        "label": "Stylesheet",
        "code": "<link rel=\"stylesheet\" href=\"engines/dashboard/quick-actions.css\">",
        "lang": "html"
      }
    ]
  },
  {
    "title": "Action group",
    "body": "<p>These are actual documentation links, not simulated buttons. Use a labelled nav for navigation, or a labelled group for independent application actions. Reuse the dropdown or command palette for larger collections.</p>",
    "examples": [
      {
        "label": "Workspace shortcuts",
        "html": "<article class=\"panel stack\">\n  <h3>Quick actions</h3>\n  <nav class=\"cluster quick-actions\" aria-label=\"Quick actions\">\n  <a href=\"{{base}}docs/dashboard/\">Open dashboard</a>\n  <a href=\"{{base}}docs/command-palette/\">Search commands</a>\n  <a href=\"{{base}}docs/split-workspace/\">Open workspace</a>\n</nav>\n</article>",
        "lang": "html"
      }
    ]
  }
],{stylesheets:["dashboard/quick-actions.css"]})
]);

export {groups};
