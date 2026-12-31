"""Build public SDK Pages HTML from self-contained instructional content. Python 3.9+ only."""
from html import escape, unescape
from pathlib import Path
import re
from textwrap import dedent

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "docs"
REPO = "https://github.com/Official-3796B/AERO-Addons-Developer-SDK"
RELEASE = REPO + "/releases/latest"
PAGES = {}


def code(label, source):
    raw = escape(dedent(source).strip("\n"))
    return ('<div class="codebox"><div class="codebar"><span>' + escape(label) +
            '</span><button type="button" aria-label="Copy code" hidden>Copy</button></div>'
            '<pre tabindex="0"><code>' + raw + '</code></pre></div>')


def section(anchor, title, body):
    return f'<section><h2 id="{anchor}">{escape(title)}</h2>{body}</section>'


def note(title, body, warning=False):
    return '<aside class="note' + (' warning' if warning else '') + '"><p><strong>' + escape(title) + '</strong></p><p>' + body + '</p></aside>'


def table(headers, rows):
    return ('<div class="table-wrap" tabindex="0"><table><thead><tr>' +
            ''.join(f'<th scope="col">{h}</th>' for h in headers) +
            '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td>{v}</td>' for v in row) + '</tr>' for row in rows) +
            '</tbody></table></div>')


def page(key,title,description,body):
    PAGES[key]=(title,description,body)


page("index","Develop an AERO Addons feature","A public, offline developer toolkit for building optional C++ add-ons for vanilla LemLib. Learn each step from the first header to private release review.",'''
<div class="inline-actions"><a class="primary" href="setup.html">Start development</a><a class="secondary" href="''' + RELEASE + '''">Download the SDK</a></div>
<div class="workflow">
<h2>From your source to a released feature</h2>
<ol>
<li><div><strong>Write in your own private workspace</strong><span>Scaffold an isolated helper or native add-on. Implement an API, not changes to someone else's project.</span></div></li>
<li><div><strong>Package &amp; verify locally</strong><span>The public SDK generates a deterministic source ZIP and candidate record. Compile and test the behavior separately.</span></div></li>
<li><div><strong>Submit privately</strong><span>Invite the official maintainer to your neutral private repository. Share only a generic public review request.</span></div></li>
<li><div><strong>Owner review &amp; encrypted publication</strong><span>Approved source is imported privately, revalidated, documented and published through the encrypted distribution catalog.</span></div></li>
</ol>
</div>
''' + note("What this site is (and is not)","This site is public. Every example ID, example implementation and example index belongs only to a fictional tutorial. The SDK includes no actual protected feature catalog or private production code. You do not need a team password to use the developer tooling; authorized installation of official features is a separate operation.") +
section("start","Choose your starting point",'''
<ul class="route-list">
<li><a href="setup.html">Set up your tools and test workspace</a><p>Windows, macOS and Linux. Python, Git, C++, and the optional VEX ARM toolchain.</p></li>
<li><a href="helper.html">Write your first helper</a><p>A full header-only C++ example, tests, a robot-config usage example and local staging.</p></li>
<li><a href="native.html">Create a compiled native add-on</a><p>Public entry header, separate implementation, namespaces, host compile and project integration.</p></li>
<li><a href="package.html">Understand each SDK command</a><p>The exact init, add and check options, record schema and deterministic archive contract.</p></li>
<li><a href="submit.html">Send a contribution for private review</a><p>Make a neutral private repository, preserve authorship, and give the team only the access needed to review.</p></li>
</ul>
''') +
section("compatibility","Supported development target",'''
<p>The schema-3 developer tools describe new isolated add-ons for LemLib <strong>0.5.6</strong> on VEX V5, with PROS kernels <strong>4.2.1 and 4.2.2</strong>. Your host computer does not need a VEX robot to scaffold, package or validate the example source. Native firmware validation requires the correct ARM toolchain and matching project headers.</p>
<p>Everything you create remains optional: installing a feature does not automatically start a task or send commands to a robot. A feature must preserve ordinary stock behavior when it is not used. See <a href="architecture.html">the architecture and safety boundary</a>.</p>
'''))

page("setup","Set up your development environment","Get the public SDK running locally, choose your operating system, and isolate the development files from any real robot project.",section("requirements","Required and optional tools",table(
["Tool","Why it matters","Verification"],
[["Python 3.9+","Run the offline, standard-library SDK. No Python packages or secrets are required by the SDK.","<code>python3 --version</code>"],
 ["Git","Version your private contribution and review changes precisely.","<code>git --version</code>"],
 ["Host C++17+ compiler","Compile and exercise isolated code on your computer.","<code>c++ --version</code>"],
 ["Supported Arm GNU toolchain","For actual ARM firmware compilation/link verification. Confirm the current authorized build's toolchain requirements.","<code>arm-none-eabi-g++ --version</code>"],
 ["Disposable robot projects","Use vanilla LemLib 0.5.6 with matching PROS V5 4.2.1 and 4.2.2 kernels. Do not change your competition project for an SDK tutorial.","Check project metadata before building."]]) + '''<p>A text editor or IDE is sufficient. The SDK never invokes PROS CLI, compiles firmware on its own, downloads an official feature, or writes to your robot project. A separate compiler/build system is needed for C++ tests.</p>''') +
section("mac","macOS",'''
<p>Install Python 3.9 or newer from your preferred trusted Python distribution. Git and Clang are available from the macOS command-line developer tools. If the shell cannot find Git or C++, request the standard tools with the command below; complete the Apple's installation dialog yourself.</p>
''' + code("Terminal · macOS",'''xcode-select --install
python3 --version
git --version
c++ --version''') + '''<p>Use a normal terminal shell. The examples use a POSIX shell and relative paths; avoid placing your private workspace in a cloud folder shared publicly. On Apple silicon, use a toolchain build compatible with your host architecture when doing the optional ARM tests.</p>''') +
section("windows","Windows",'''
<p>Install Python 3.9+ and Git for Windows from their official distributions. Enable the Python launcher or add Python to your own PATH according to your installation preference. In Git Bash, use the same shell examples on this site; if <code>python3</code> is unavailable, replace it with <code>py -3</code> in a Windows terminal. For host compilation, use a C++17-compatible compiler such as Clang or GCC for your Windows toolchain, or adapt the compile command to your installed MSVC toolset.</p>
''' + code("PowerShell · verification",'''py -3 --version
git --version
Get-Command c++ -ErrorAction SilentlyContinue
# If your ARM toolchain is already installed:
Get-Command arm-none-eabi-g++ -ErrorAction SilentlyContinue''') + '''<p>Git Bash is recommended for the multi-line commands containing <code>\\</code>. In PowerShell, run commands on one line or use PowerShell's backtick continuation. Use LF in source files so the same reviewed bytes produce the same archive.</p>''') +
section("linux","Linux",'''
<p>Install Python 3.9+ and Git from the distribution's trusted package manager. Your package names vary by distribution; on Ubuntu/Debian install the equivalent of python3, git and build-essential if they are not already present. Check the actual versions.</p>
''' + code("Terminal · Ubuntu/Debian example",'''sudo apt update
sudo apt install python3 git build-essential
python3 --version
git --version
c++ --version''') + '''<p>For other distributions, use their native package manager. Native robot tests require the same ARM target, headers and build settings expected by the release; host GCC alone cannot prove an ARM link.</p>''') +
section("workspace","Clone or download the SDK",'''
<p>If you prefer not to clone anything, use the <a href="''' + RELEASE + '''">public SDK release</a> ZIP and extract it. The ZIP contains the generic tooling and offline guides. Keep the source checkout and private contribution tree separate.</p>
''' + code("Terminal · public SDK checkout",'''git -c core.autocrlf=false clone https://github.com/Official-3796B/AERO-Addons-Developer-SDK.git
cd AERO-Addons-Developer-SDK
python3 scripts/feature_release.py --help
python3 scripts/feature_release.py check
python3 -m unittest discover -s tests -v''') + '''
<p>The initial check reports an empty local index. This is expected. The unit tests use fictional data and perform host C++ smoke tests when an appropriate compiler is available. Nothing contacts the protected catalog.</p>
''' + code("Local workspace layout",'''your-development-folder/
  AERO-Addons-Developer-SDK/      # public tooling; run SDK commands here
  private-contribution/       # your private source and tests
  private-staging/            # generated candidate ZIPs and indexes
  robot-test-421/             # disposable stock V5 project
  robot-test-422/             # second disposable stock V5 project''') + note("Keep boundaries separate","Don't use your competition robot project as the SDK staging directory. Never place actual source, metadata, or credentials into the public SDK checkout. Start the <a href='helper.html'>first helper tutorial</a> from the SDK root.")))

page("architecture","How the feature ecosystem works","Understand the difference between generic tooling, optional feature source, the installation engine and the protected production catalog.",section("boundaries","The public and private boundaries",table(["Surface","Responsibility","What it does not do"],[
["Public SDK","Generate isolated source layout, local candidate records, reproducible ZIPs and validation.","No production catalog, official feature source, live installation, or credentials."],
["Your private submission","Actual C++ implementation, API documentation, version candidate and test evidence.","No automatic publication or access to other contributors' work."],
["Private owner review","Reconcile exact IDs/versions, compatibility, dependencies, immutable pins, authorship, test evidence and tuning documents.","Review access is not general access to the production Depot."],
["Encrypted distribution","Publish reviewed packages and catalog as authenticated ciphertext; authorized clients authenticate before displaying the feature catalog.","No plaintext official catalog or source publication."],
["Marketplace client","After authentication, resolve optional selections, verify source, build matching native headers/archive or install helpers, and track ownership.","Installing never uploads firmware or actuates hardware."]]) +
note("No password in this SDK","The developer tooling does not know or need the team password. A production package is never authorized by a locally generated candidate index. The owner must independently accept and publish the encrypted release.")) +
section("types","Choose a package kind",table(["Kind","Appropriate for","Robot-side include"],[
["<code>helper</code>","Header-only reusable functions, lightweight sensor decision logic, game-specific utilities. No separate source compilation required.","<code>pluslib_extensions/api.hpp</code>"],
["<code>native-additive</code>","Reusable algorithms that need separate compiled C++ files and a cohesive optional API. Native compilation occurs on demand.","<code>pluslib/api.hpp</code>"]]) +
'''<p>New public SDK contributors may choose either isolated kind. Do not create a package that overwrites another add-on, alters shared stock files, supplies an entire robot project or replaces the generated umbrella headers yourself. A game-specific feature belongs in its own helper, separate from reusable motion/control infrastructure.</p>
<p>Feature source code can be header-only even when it's a complex local calculation. Choose <code>native-additive</code> only when a reusable compiled implementation is the right design; avoid unnecessary native builds.</p>''') +
section("optional","Design every add-on to be opt-in",'''
<ul><li>Installing, including, constructing ordinary configuration or reading data must not start motor motion, asynchronous control, or automatic sensor writes.</li><li>Use explicit user configuration and activate operations only from an intentional caller. Define behavior when disabled, canceled, timed out or given invalid data.</li><li>Own code paths and names strictly inside your feature's namespace. A user's source files and existing headers are not your files to edit.</li><li>When a native package depends on another native package, declare that relationship. When features conflict, reject the incompatible selection rather than silently uninstalling something.</li><li>Do not use the packaging system to run arbitrary installer scripts, download external code, build unrelated components or upload firmware.</li></ul>
''') +
section("ownership","What happens during installation and removal",'''
<p>A verified helper contains only its own headers. The installer installs those paths and regenerates the relevant umbrella header. A native selection is combined into one matching LemLib archive and public headers using the local supported ARM compiler; installing another native feature can require rebuilding that selected profile.</p>
<p>The installer tracks what it owns. Removing a feature must not delete unrelated user files. A selected feature's prerequisites cannot be removed while a dependent package still needs them. Removing the last native feature must restore verified stock headers/archive. If the project was externally modified, stop and inspect it rather than overwrite the user's changes. See <a href="operations.html">installation, updates and rollback</a> for practical checks.</p>
''') +
section("workflow","Development and release are different",'''
<p>Developers use the SDK to build a local review object and a deterministic artifact. The resulting index starts empty, as it should. A production identity is assigned only after private review. In a live authorized Marketplace session, a compatible new published feature can be discovered independently of the app version, and existing versions stay pinned unless the project owner chooses an update.</p>
'''))

page("helper","Build your first header-only helper","Follow a fictional number-window utility from empty folder to C++ API, example robot usage, tests, and a verifiable candidate ZIP.",section("scaffold","1. Scaffold your feature",'''
<p>The example checks whether a numeric reading is in an inclusive interval. It has no hardware ownership, side effects, or dependencies. It is intentionally fictional.</p>
''' + code("Terminal · SDK root",'''python3 scripts/feature_release.py init \\
  --id number-window-demo --kind helper \\
  --name "Number Window (fictional)" \\
  --description "Checks whether a reading is inside an interval." \\
  --out ../private-contribution/extensions/number-window-demo''') +
code("Generated layout",'''private-contribution/extensions/number-window-demo/
  feature.json
  README.md
  files/
    include/pluslib_extensions/number-window-demo/api.hpp''') +
'''<p>Open <code>feature.json</code> and confirm the generated ID, kind, entry header and compatibility lists. Edit its display name or description if your design changes. Do not add a compiler flag, external path or URL. See <a href="package.html#recipe">the complete recipe contract</a>.</p>''') +
section("implementation","2. Implement the C++ header",'''
<p>Replace the generated midpoint demonstration in the exact package entry header with this simple interface. The only source file belongs to the helper's own directory.</p>
''' + code("C++ · files/include/pluslib_extensions/number-window-demo/api.hpp",'''#pragma once
namespace pluslib_extensions::feature_number_window_demo {
constexpr bool inWindow(double reading, double lower, double upper) {
    return lower <= upper && lower <= reading && reading <= upper;
}
}  // namespace pluslib_extensions::feature_number_window_demo''') +
'''<p>The function returns <code>true</code> for ordered inclusive bounds and <code>false</code> if the bounds are reversed or the reading is outside the range. The reading and bounds must share units. A NaN input compares false; for a real device, validate finite values and sensor status separately before feeding them into decision logic.</p><p><code>constexpr</code> makes simple compile-time assertions possible. There is no global object, hardware or task. A namespace is not a folder, but we make the namespace feature-specific to avoid symbol collisions.</p>''') +
section("host-test","3. Write and run host tests",'''
<p>Store tests outside <code>files/</code>; the source ZIP contains only the files needed by the user's feature. Save the following as <code>extensions/number-window-demo/tests/test.cpp</code> in your private contribution directory.</p>
''' + code("C++ · tests/test.cpp",'''#include "pluslib_extensions/number-window-demo/api.hpp"
#include <cassert>
#include <limits>

using pluslib_extensions::feature_number_window_demo::inWindow;
static_assert(inWindow(15.0, 10.0, 20.0));
static_assert(inWindow(10.0, 10.0, 20.0));
static_assert(inWindow(20.0, 10.0, 20.0));
static_assert(!inWindow(21.0, 10.0, 20.0));
static_assert(!inWindow(15.0, 20.0, 10.0));

int main() {
    assert(!inWindow(std::numeric_limits<double>::quiet_NaN(),
                     10.0, 20.0));
    assert(!inWindow(9.9, 10.0, 20.0));
}''') +
code("Terminal · SDK root, macOS/Linux/Git Bash with GCC/Clang",'''HELPER=../private-contribution/extensions/number-window-demo
mkdir -p ../private-staging
c++ -std=c++17 -Wall -Wextra -Werror \\
  -I "$HELPER/files/include" \\
  "$HELPER/tests/test.cpp" \\
  -o ../private-staging/window-test
../private-staging/window-test''') +
'''<p>With a compatible host compiler, these assertions should pass and the program should exit zero, normally producing no text. Adapt the compiler command for your actual Windows compiler. Record what you actually ran and the result. A passing host test does not verify sensor accuracy or robot firmware compatibility.</p>''') +
section("robot","4. Show safe robot usage",'''
<p>In a disposable authorized LemLib test project, after the owner has installed an approved version of the corresponding feature, the robot uses the generated helper umbrella. The source entry header is what package-level tests include, not the normal robot API. For the fictional example below, imagine the feature has been accepted and installed in a test fixture. It is not a production installable package.</p>
''' + code("C++ · illustrative safe src/main.cpp",'''#include "main.h"
#include "pluslib_extensions/api.hpp"

void initialize() {
    pros::lcd::initialize();
    const bool inRange =
        pluslib_extensions::feature_number_window_demo::inWindow(
            15.0, 10.0, 20.0);
    pros::lcd::set_text(1, inRange ? "Inside range" : "Outside range");
}

void disabled() {}
void competition_initialize() {}
void autonomous() {}
void opcontrol() {
    while (true) {
        pros::delay(20);
    }
}''') + note("No motion or sensor activation","This main.cpp uses fixed illustrative numbers and displays a result. It does not create motors, upload firmware or read sensors. Keep existing robot entry points and adapt only the call when integrating into your own authorized test project.")) +
section("document","5. Document how to use it",'''
<p>Replace the generated README with purpose, precise signature and invalid-input behavior, the include, a complete usage example, tuning/calibration guidance and actual validation evidence. This utility has no dynamic controller gain; its range is a user setting. Explain that bounds are chosen in the same units as measurements, and show how to test the boundaries. Never claim fixed numbers are universal settings.</p>
''' + code("Markdown · extensions/number-window-demo/README.md (excerpt)",'''# Number Window (fictional)
A header-only inclusive interval check.
## Public API
constexpr bool inWindow(double reading, double lower, double upper);
- Returns true at either endpoint when lower <= upper.
- Returns false for reversed bounds, outside values and NaN readings.
## Setup and example
Include pluslib_extensions/api.hpp after authorized installation.
## Calibration
Measure representative readings. Choose bounds in the same units.
Check one value below, inside, at each endpoint and above.
## Tests
Run the host assertions; record actual command and output.
## Credits and license
Identify the author's original work and upstream notices.''') +
'''<p>For a full reusable documentation template, see <a href="feature-docs.html">writing an API and tuning guide</a>.</p>''') +
section("stage","6. Stage and verify",code("Terminal · SDK root",'''python3 scripts/feature_release.py add \\
  --id number-window-demo --version 0.1.0 \\
  --source ../private-contribution/extensions/number-window-demo \\
  --out ../private-staging/window-010

python3 scripts/feature_release.py check \\
  --index ../private-staging/window-010/feature-manifest-v3.json \\
  --prior feature-manifest-v3.json \\
  --asset ../private-staging/window-010/number-window-demo-0.1.0.zip \\
  --verify-tree ../private-contribution''') + '''<p>Expected: a source ZIP, candidate index and a verification report. No real package list or robot project is touched. Retain the source for review; the reviewer can recreate the artifact. Continue to <a href="native.html">the compiled native example</a> or <a href="submit.html">private submission</a>.</p>'''))

page("native","Build a compiled native add-on","Create a fictional native C++ algorithm with a separate entry header and implementation, then test its linkage and stage it alongside a helper.",section("scaffold","1. Create the native source layout",'''
<p>Here the example takes two numeric samples and returns their arithmetic mean. This is a synthetic API chosen to show separate source compilation, not an actual protected feature. In real work, keep your feature small, opt-in and independently testable.</p>
''' + code("Terminal · SDK root",'''python3 scripts/feature_release.py init \\
  --id sample-mean-demo --kind native-additive \\
  --name "Sample Mean (fictional)" \\
  --description "Returns the arithmetic mean of two samples." \\
  --out ../private-contribution/extensions/sample-mean-demo''') +
code("Generated layout",'''extensions/sample-mean-demo/
  feature.json
  README.md
  files/overlay/sample-mean-demo/
    include/pluslib/addons/sample-mean-demo/api.hpp
    src/lemlib/addons/sample-mean-demo/midpoint.cpp''') +
'''<p>All new native source files go in this feature-owned public include and private source directory. A new feature must not replace stock headers or another feature's files. You may rename <code>midpoint.cpp</code> to <code>mean.cpp</code> within its source directory; replace the scaffold rather than keeping two definitions.</p>''') +
section("code","2. Write a declaration and definition",code("C++ · include/pluslib/addons/sample-mean-demo/api.hpp",'''#pragma once

namespace lemlib::addons::feature_sample_mean_demo {
double mean(double first, double second);
}''') +
code("C++ · src/lemlib/addons/sample-mean-demo/mean.cpp",'''#include "pluslib/addons/sample-mean-demo/api.hpp"

namespace lemlib::addons::feature_sample_mean_demo {
double mean(double first, double second) {
    return first / 2.0 + second / 2.0;
}
}''') +
'''<p>The header declares the signature. The .cpp file provides the definition, so a caller must link the compiled implementation. Both use the real <code>lemlib::addons</code> namespace. The user-facing <code>pluslib</code> name is an alias; never open a new <code>namespace pluslib</code> block to define your compiled implementation. Explain behavior for extreme floating-point inputs, permitted units and any non-finite data limitations.</p>''') +
section("test","3. Compile and link a host test",'''
<p>Save a test outside <code>files/</code> in the same feature directory. This test uses the isolated package header plus the actual compiled source. It checks the API linkage, not only a header declaration.</p>
''' + code("C++ · tests/test.cpp",'''#include "pluslib/addons/sample-mean-demo/api.hpp"
#include <cassert>
#include <cmath>

int main() {
    using lemlib::addons::feature_sample_mean_demo::mean;
    assert(mean(4.0, 8.0) == 6.0);
    assert(mean(-4.0, 4.0) == 0.0);
    assert(std::abs(mean(0.2, 0.4) - 0.3) < 1e-12);
}''') +
code("Terminal · SDK root using GCC/Clang",'''NATIVE=../private-contribution/extensions/sample-mean-demo
OVERLAY="$NATIVE/files/overlay/sample-mean-demo"
mkdir -p ../private-staging
c++ -std=c++17 -Wall -Wextra -Werror \\
  -I "$OVERLAY/include" \\
  "$OVERLAY/src/lemlib/addons/sample-mean-demo/mean.cpp" \\
  "$NATIVE/tests/test.cpp" \\
  -o ../private-staging/mean-test
../private-staging/mean-test''') +
'''<p>If the generated filename was left as <code>midpoint.cpp</code>, use that path in the compile command. Test a double negative/positive case, equality, arithmetic precision and behavior with invalid inputs if your actual API promises it. For a real native feature, repeat representative compile/link verification for the supported VEX V5 kernels in the <a href="testing.html">test workflow</a>.</p>''') +
section("robot","4. Use the generated robot API safely",'''
<p>After an authorized installation in a disposable project, native feature entry declarations are brought in by the generated umbrella. Test actual integration with <code>pluslib/api.hpp</code>. This demonstration is illustrative and not an available production feature.</p>
''' + code("C++ · illustrative safe src/main.cpp",'''#include "main.h"
#include "pluslib/api.hpp"
#include <cstdio>

void initialize() {
    pros::lcd::initialize();
    const double value =
        pluslib::addons::feature_sample_mean_demo::mean(4.0, 8.0);
    char text[48];
    std::snprintf(text, sizeof(text), "Example mean: %.2f", value);
    pros::lcd::set_text(1, text);
}

void disabled() {}
void competition_initialize() {}
void autonomous() {}
void opcontrol() {
    while (true) {
        pros::delay(20);
    }
}''') + note("Integration is explicit","The code prints synthetic sample values. It never drives hardware. In a real project preserve your existing entry points, call the feature only where appropriate, and use independently validated actuator safety logic.")) +
section("package","5. Stage the new native feature",'''
<p>If you completed the helper tutorial first, retain its local version record by using its proposed index as the starting point. If you're starting only with the native example, use the empty root index and a private tree containing only this feature.</p>
''' + code("Terminal · SDK root, after helper tutorial",'''python3 scripts/feature_release.py add \\
  --index ../private-staging/window-010/feature-manifest-v3.json \\
  --id sample-mean-demo --version 0.1.0 \\
  --source ../private-contribution/extensions/sample-mean-demo \\
  --out ../private-staging/mean-010

python3 scripts/feature_release.py check \\
  --index ../private-staging/mean-010/feature-manifest-v3.json \\
  --prior ../private-staging/window-010/feature-manifest-v3.json \\
  --asset ../private-staging/mean-010/sample-mean-demo-0.1.0.zip \\
  --verify-tree ../private-contribution''') +
'''<p>The validator recomputes exact source bytes and checks that the earlier local record was not modified. Neither generated ZIP nor index is an official release. Explicit dependencies and exclusions can now be explored with the <a href="relationships.html">synthetic native graph tutorial</a>.</p>'''))

page("package","SDK commands and package schema","A complete reference for init, add, check, source layouts, records and the safety rules enforced by the public tooling.",section("commands","Command reference",table(["Command","What it does","Required or common flags"],[
["<code>init</code>","Creates an empty feature directory with a recipe, README template, public API and synthetic implementation.","<code>--id</code>, <code>--kind</code>, <code>--name</code>, <code>--description</code>, <code>--out</code>; optional repeatable <code>--requires</code> and <code>--conflicts</code>."],
["<code>add</code>","Reads actual source files and creates a deterministic ZIP and append-only local schema-3 index.","<code>--id</code>, <code>--version</code>, <code>--source</code>, <code>--out</code>; optional <code>--index</code> and <code>--allow-external</code>."],
["<code>check</code>","Validates records, optionally compares history, exact asset bytes, source tree and selected versions.","<code>--index</code>; optional <code>--prior</code>, repeatable <code>--asset</code>, <code>--verify-tree</code>, repeatable <code>--select ID:VERSION</code>, <code>--allow-external</code>."]]) +
code("Terminal · command help",'''python3 scripts/feature_release.py --help
python3 scripts/feature_release.py init --help
python3 scripts/feature_release.py add --help
python3 scripts/feature_release.py check --help''') +
'''<p>Run these commands from the public SDK root. The default index for <code>add</code> and <code>check</code> is the empty <code>feature-manifest-v3.json</code> shipped with the SDK; explicitly select the correct previous candidate when staging multiple features. There are no download, install, release, encryption or robot upload options.</p>''') +
section("recipe","Feature recipe: exact fields",code("JSON · fictional native feature.json",'''{
  "id": "sample-mean-demo",
  "kind": "native-additive",
  "name": "Sample Mean (fictional)",
  "description": "Returns the arithmetic mean of input samples.",
  "header": "pluslib/addons/sample-mean-demo/api.hpp",
  "lemlib_versions": ["0.5.6"],
  "kernel_versions": ["4.2.1", "4.2.2"]
}''') +
table(["Field","Validation and reasoning"],[
["<code>id</code>","Unique lowercase ASCII starting with a letter, optional single dashes between nonempty parts, max 40 chars. Do not use generic reserved IDs or Windows device names. Private owner checks against real package identities."],
["<code>kind</code>","Exactly <code>helper</code> or <code>native-additive</code>. Once a local version record exists the kind cannot change."],
["<code>name</code>","Printable, nonempty, max 80 chars, no surrounding whitespace. Honest display name."],
["<code>description</code>","Printable, nonempty, max 400 chars, no surrounding whitespace. State actual behavior."],
["<code>header</code>","Exact isolated entry header generated from ID/kind. Helper: <code>pluslib_extensions/&lt;id&gt;/api.hpp</code>. Native: <code>pluslib/addons/&lt;id&gt;/api.hpp</code>."],
["<code>lemlib_versions</code>","Exact list <code>[\"0.5.6\"]</code>."],
["<code>kernel_versions</code>","Exact list <code>[\"4.2.1\", \"4.2.2\"]</code>."],
["<code>requires</code>, <code>conflicts</code>","Optional lists of unique IDs. No self-relationship, duplicate or ID in both lists. See <a href='relationships.html'>dependency rules</a>."]]) +
'''<p>Do not add fields or hand-edit the generated header location. The recipe is validated against the kind and ID. Never embed commands, URLs, external download instructions, arbitrary destination paths, secrets or a script entry point.</p>''') +
section("layout","Allowed source directories",table(["Feature kind","Package-owned paths","Supported members"],[
["Header-only helper","<code>files/include/pluslib_extensions/&lt;id&gt;/</code>","Required <code>api.hpp</code> plus optional .h/.hpp, exact LICENSE or NOTICE.md within that public directory."],
["Native-additive (public)","<code>files/overlay/&lt;id&gt;/include/pluslib/addons/&lt;id&gt;/</code>","Required <code>api.hpp</code> plus optional .h/.hpp."],
["Native-additive (implementation)","<code>files/overlay/&lt;id&gt;/src/lemlib/addons/&lt;id&gt;/</code>","Optional .cpp, .h or .hpp files. Avoid private implementation symbols leaking into global namespace."]]) +
'''<p>The source ZIP is built only from the feature's <code>files/</code> tree. Put README, test evidence, diagrams and test source in the private contribution outside this directory. Every file must be nonempty, regular and unlinked; no firmware binaries, scripts, symlinks, path traversal or ambiguous Windows names. Source paths are ASCII and at most 200 characters. Each package supports at most 64 regular files, each up to 1 MiB, with total ZIP at most 4 MiB. Case-insensitive name collisions and native object-name collisions are rejected.</p>''') +
section("records","What add generates",'''
<p>A candidate version is a strict <code>MAJOR.MINOR.PATCH</code> numeric version with each component no greater than 999999, no leading zeros, no prerelease/build suffix, and minimum 0.0.1. <code>add</code> reads the recipe, nonempty README, and isolated source. It records exact metadata, archive size, SHA-256, per-member hashes and relationships, then builds a deterministic ZIP with sorted member names, ZIP_STORED mode, fixed timestamp and regular file permissions.</p>
''' + code("JSON · schematic empty local starting index",'''{"schema": 3, "features": {}}''') +
'''<p>Each new candidate fills <code>features[ID][VERSION]</code>. Required schema-3 record fields include <code>size</code>, <code>sha256</code>, <code>members</code>, <code>metadata</code>, <code>requires</code>, <code>conflicts</code>, plus two reserved legacy compatibility placeholders (<code>motion_compat</code> = null and <code>tested_gains</code> = {}). Do not edit these reserved keys. They exist for format compatibility but do not implement old built-in overlays in the public SDK. All hashes and metadata records are generated from the candidate source, not invented by hand.</p>
''' + note("Local candidate, never production","A generated ZIP and schema-3 candidate index are evidence for review. The current private owner recomputes the authoritative package with the actual protected catalog, verifies every relationship and records exact production pins. A local version number does not guarantee that ID/version is available in production.")) +
section("verification","A rigorous verification sequence",code("Terminal · staging and independent verification",'''python3 scripts/feature_release.py add \\
  --index feature-manifest-v3.json \\
  --id number-window-demo --version 0.1.0 \\
  --source ../private-contribution/extensions/number-window-demo \\
  --out ../private-staging/window-010

python3 scripts/feature_release.py check \\
  --index ../private-staging/window-010/feature-manifest-v3.json \\
  --prior feature-manifest-v3.json \\
  --asset ../private-staging/window-010/number-window-demo-0.1.0.zip \\
  --verify-tree ../private-contribution''') +
'''<p><code>--prior</code> rejects modified or removed existing records. <code>--asset</code> checks the ZIP is exactly pinned, including member inventory, hashes, safe member types, and canonical serialization. <code>--verify-tree</code> regenerates the latest version of each indexed feature from its actual candidate source directory and validates the recipe and guide. It also requires all locally indexed feature directories to exist and no extra ones.</p>
<p>To independently reproduce an artifact, repeat <code>add</code> into a new output directory from the exact same input and prior index. Compare ZIP SHA-256 or bytes; any difference must be investigated. Keep the output separate from the source directory. Don't overwrite an old published candidate or retag it to a different byte sequence.</p>
<p>For local relationship selections use <code>check --select ID:VERSION</code> with one option per selected feature. For a private dependency whose ID you are authorized to know but that cannot be disclosed in this public workspace, use <code>--allow-external</code> on your private candidate checks; production review remains mandatory.</p>''') +
section("source-contract","Package source is data during validation",'''
<p>The SDK checks files and computes hashes without executing any submitted C++ code, installing packages, or writing robot projects. C++ tests run separately under your control. This separation helps owners review source before compiling an unfamiliar submission. The public SDK is not a general-purpose build/deployment tool; see the <a href="testing.html">host and VEX validation steps</a> next.</p>
'''))

page("relationships","Declare dependencies and conflicts","Manage optional features without silently adding unrelated ones, breaking their prerequisites or permitting incompatible selections.",section("semantics","Understand the relationship rules",table(["Relationship","Meaning","Example behavior"],[
["<code>requires</code>","One native feature needs another native feature in the same effective selection.","If the dependency is absent, a selection is invalid. The official installer can preview the required closure."],
["<code>conflicts</code>","These IDs must never be active together. Either type may declare a conflict.","Both orderings must fail. The installer should never auto-remove an unrelated feature to resolve it."]]) +
'''<p>A helper is deliberately header-only and cannot declare prerequisites under this schema. Only native features may require native features. A conflict can be between native/native or helper/native/helper. Each relationship uses a unique actual feature ID in an authorized private context; do not disclose protected IDs in public issues. A feature cannot require or conflict with itself, declare duplicates, or list the same target in both arrays. Required relationships must be acyclic.</p>''' +
note("Make dependencies meaningful","Declare a requirement only when the dependent package calls the required package or genuinely cannot function safely without it. Do not add speculative dependencies or bundle unrelated features.")) +
section("sandbox-graph","Create a fictional native graph",'''
<p>This tutorial assumes the <a href="native.html">sample mean example</a> is already staged at 0.1.0. Create a second independent native candidate as a fictional alternative; then create a third feature that requires the original native package and conflicts with this alternative. This demonstrates both constraints without revealing real names.</p>
''' + code("Terminal · optional alternative",'''python3 scripts/feature_release.py init \\
  --id alternate-demo --kind native-additive \\
  --name "Alternate (fictional)" \\
  --description "Fictional alternative for conflict testing." \\
  --out ../private-contribution/extensions/alternate-demo

python3 scripts/feature_release.py add \\
  --index ../private-staging/mean-010/feature-manifest-v3.json \\
  --id alternate-demo --version 0.1.0 \\
  --source ../private-contribution/extensions/alternate-demo \\
  --out ../private-staging/alternate-010''') +
code("Terminal · dependent fictional candidate",'''python3 scripts/feature_release.py init \\
  --id sample-filter-demo --kind native-additive \\
  --name "Sample Filter (fictional)" \\
  --description "Demonstrates dependency and conflict declarations." \\
  --requires sample-mean-demo \\
  --conflicts alternate-demo \\
  --out ../private-contribution/extensions/sample-filter-demo

python3 scripts/feature_release.py add \\
  --index ../private-staging/alternate-010/feature-manifest-v3.json \\
  --id sample-filter-demo --version 0.1.0 \\
  --source ../private-contribution/extensions/sample-filter-demo \\
  --out ../private-staging/filter-010''') +
'''<p>The scaffold is placeholder code and intentionally not a real filter. Its recipe shows the relationship arrays. Keep these examples local and never submit them unchanged.</p>''' +
code("JSON · relationship fields in the fictional recipe",'''"requires": ["sample-mean-demo"],
"conflicts": ["alternate-demo"]''')) +
section("test-selection","Check combinations before submission",code("Terminal · allowed exact selection",'''python3 scripts/feature_release.py check \\
  --index ../private-staging/filter-010/feature-manifest-v3.json \\
  --select sample-mean-demo:0.1.0 \\
  --select sample-filter-demo:0.1.0''') +
code("Terminal · intentionally denied: missing dependency",'''python3 scripts/feature_release.py check \\
  --index ../private-staging/filter-010/feature-manifest-v3.json \\
  --select sample-filter-demo:0.1.0''') +
code("Terminal · intentionally denied: explicit conflict",'''python3 scripts/feature_release.py check \\
  --index ../private-staging/filter-010/feature-manifest-v3.json \\
  --select sample-filter-demo:0.1.0 \\
  --select alternate-demo:0.1.0 \\
  --select sample-mean-demo:0.1.0''') +
'''<p>The first must exit successfully; the last two must fail. Reverse the argument order and confirm the conflict still fails. Use these tests to verify declarative constraints, not to claim code can actually link together. After private owner review, the authentic installers must also prove that removal of a required feature is denied while a dependent remains selected.</p>''') +
section("external","Private production relationship references",'''
<p>The public SDK does not contain production IDs. If you are authorized to reference a private package, record the relationship in the private source recipe and test against the authorized source or using the owner's review fixture. A fresh local index cannot resolve that ID. The explicit <code>--allow-external</code> option permits unresolved relationship references in private candidate staging and emits a warning; it never validates them against any official catalog, bypasses authentication, or installs anything.</p>
<p>Do not include the real relationship in a public issue, PR, error report or example. The authorized maintainer checks target identity, package kind, every actual version relationship and the full graph before accepting a contribution.</p>
''' + code("Command form · private-only workspace",'''python3 scripts/feature_release.py add --allow-external \\
  --id sample-filter-demo --version 0.1.1 \\
  --index ../private-staging/filter-010/feature-manifest-v3.json \\
  --source ../private-contribution/extensions/sample-filter-demo \\
  --out ../private-staging/filter-review''') +
'''<p>The command above shows option syntax only; the fictional graph resolves locally already. A real unresolved constraint belongs in your private candidate and must be explained privately to the owner.</p>'''))

page("testing","Test your code on host and VEX","Learn the difference between structural verification, C++ behavior checks, actual firmware compilation, and supervised hardware testing.",section("levels","Four different kinds of evidence",table(["Level","What you can prove","What it cannot prove"],[
["SDK validation","Metadata, allowed paths, reproducible bytes, append-only records, known dependency/conflict selections.","Algorithm quality, ABI correctness, latency or real robot behavior."],
["Host unit tests","Deterministic pure calculations, edge cases, compiler diagnostics and host linkage.","PROS kernel/ARM linking, hardware timing and sensor accuracy."],
["ARM V5 compile &amp; link","Matching toolchain can compile/link source and actual consumer calls against supported kernels.","Real physical accuracy, stability, motor safety or competition eligibility."],
["Supervised robot tests","Measured behavior in a controlled setup, actual sensor and actuator conditions.","Universal correctness under unmeasured loads, battery conditions or fields."]]) +
note("Be precise about test claims","Separate host, simulation, compile/link and hardware results. If an actual robot was not tested, say so. Do not claim competition compliance solely because a program builds or runs.")) +
section("host","Host C++ test checklist",'''
<p>Keep test source outside the package's <code>files/</code> tree and include the real isolated entry header. A helper usually links from its header only; a compiled add-on must explicitly compile/link its implementation .cpp files. Run normal, boundary, invalid and failure cases. For functions with state, test reset/reuse as well as startup. For time-dependent logic, inject a clock or simulate bounded sample intervals instead of calling real hardware.</p>
''' + code("Terminal · examples and public tooling tests",'''# From the public SDK root
python3 -m unittest discover -s tests -v

# In your private source workspace, use the command
# appropriate for the implementation files and include path.
c++ -std=c++17 -Wall -Wextra -Werror \\
  -I /path/to/feature-owned/include \\
  /path/to/private/test.cpp \\
  -o /path/to/private/staging/host-test
/path/to/private/staging/host-test''') +
'''<p>The last command is a helper illustration with placeholders, not an exact OS path. See the <a href="helper.html#host-test">helper-specific</a> and <a href="native.html#test">native-specific</a> runnable examples. Add a native implementation .cpp to the compile command when required. If your compiler supports sanitizers, consider address/undefined-behavior checks on host builds; record the compiler and flags actually used.</p>''') +
section("arm","Actual ARM firmware validation",'''
<ol><li>Create two clean disposable stock V5 projects, one per supported PROS kernel (4.2.1 and 4.2.2), both with vanilla LemLib 0.5.6. Inspect the project metadata to confirm these versions; never assume a folder name proves them.</li><li>Install the supported ARM compiler tooling from the trusted toolchain distribution. Confirm that your build system selects it (not your desktop compiler) using its reported version and target. Record the compiler and kernel versions in the review evidence.</li><li>For reviewed candidate integration, use a private test-only harness supplied or approved by the owner that takes the exact locally verified candidate bytes. Never edit the production trust root, impersonate the encrypted distribution, force a private package into a real user's cache, or install unreviewed firmware on a robot. If you cannot run an authorized test harness, submit your source/host tests and explicitly leave ARM assembly/installation verification to the owner.</li><li>Test the actual consumer header: the generated native umbrella or helper umbrella, with an example call in a test project's entry points. Link a V5 firmware output through the project's normal build process.</li><li>Repeat with all legal dependent combinations and prohibited combinations under the private authoritative catalog. Confirm the expected behavior and clean build changes, inspect any warnings and avoid firmware upload.</li></ol>
''' + code("Terminal · when compiler is configured",'''arm-none-eabi-g++ --version
arm-none-eabi-g++ -dumpmachine
# Inspect a real locally linked test firmware if produced:
arm-none-eabi-readelf -h bin/firmware.elf''') +
'''<p>The actual firmware output path depends on your project/build setup. The above ELF path is illustrative: substitute the output your verified project actually produced. If your installed IDE/project uses GNU Make, a clean local build may be done with <code>make clean</code> then <code>make</code>, using that project's normal verified configuration. Do not run any upload command. The public SDK itself never requires PROS CLI or performs either type of build.</p>
''' + note("Validate the exact artifact","Private owner builds must be pinned to the same approved source package, metadata and compiler inputs tested in review. Passing a host test against a modified worktree does not prove a different staged ZIP works.")) +
section("install-tests","Verify optional installation and ownership",'''
<p>On an authorized disposable fixture, record file hashes before installing. Preview should not modify project source, firmware or cache. Accepted install should change only owned files and the necessary generated archive/headers. Check that a second feature can be selected without overwriting the first. Verify invalid/stale version pins fail without changing files.</p>
<p>Then update just one feature, confirm unrelated versions stay pinned, remove a dependent before its prerequisite and compare the final deleted/restored paths with the baseline. Removing the last native feature should restore the verified stock project files; compare against original snapshots. If a project has local edits, stop and inspect instead of bypassing ownership checks.</p>
''') +
section("hardware","Supervised calibration only",'''
<p>If a real feature needs sensor or actuator trials, plan them separately from SDK packaging. Agree on a clear stop/disable mechanism, verify communication and position readings before commands, use a controlled area and appropriate supervision, and start with conservative settings under the team's ordinary safety procedures. No test here drives hardware, and no contributor is required to upload firmware just to demonstrate structural compatibility.</p>
<p>Record exact measured values, conditions, units, calibration steps and edge cases in the private README. If you cannot responsibly test on hardware, state that. Do not use AI-generated code contrary to applicable competition rules.</p>
''') +
section("evidence","A reviewer-ready test report",code("Markdown · private test report template",'''## Environment
- SDK revision:
- Host OS / C++ compiler:
- LemLib version: 0.5.6
- Kernel 4.2.1 result:
- Kernel 4.2.2 result:
- ARM compiler exact version / target:

## Reproduction
1. Scaffold or clone the exact source revision.
2. Run these exact host commands:
3. Run add/check with the candidate index and source paths:
4. Run authorized ARM compile/link steps:
5. Verify legal/illegal combinations and stock restoration:

## Results and limits
- Exact artifact SHA-256:
- Assertions / compile output:
- Hardware trials actually performed, if any:
- Untested hardware, conditions, or unresolved issues:
- Credits and license:''' ) +
'''<p>Keep the report in the private contribution repository. Remove secrets and actual production metadata from test logs. Do not upload sensitive logs to the generic public review issue.</p>'''))

page("feature-docs","Write feature API and tuning documentation","Create the private README that explains exactly how your feature works, which settings users need to adjust, and how they can verify results.",section("contract","Every feature needs its own guide",'''
<p>The owner uses your submitted README and test evidence to build the protected guide for the approved feature. A good README lets someone understand the algorithm, safely integrate it into a project, and tune it without reading the internal implementation. Write before finalizing your candidate; if the implementation changes, revise the example and parameter descriptions to match.</p>
<ul><li>Begin with the problem the feature solves, what it does not do, and prerequisites. Clearly explain the ownership boundary and whether it calculates values or explicitly controls devices.</li><li>Include a short setup checklist, exact public header, namespace, minimal working code and safe defaults. For numeric values specify units, ranges, sign convention, valid inputs and failure handling.</li><li>Provide API signatures matching the source. Document returns, fields, optional arguments, default values, memory/threading and timing assumptions. Include a realistic example per public function.</li><li>Write feature-specific tuning/calibration instructions. If no adjustable setting exists, state why and how to verify correct behavior instead.</li><li>List exact test commands, what passed, what failed or remains unverified, required compatibility, author credits and licensing.</li></ul>
''') +
section("api","An API reference example",'''
<p>For the fictional number-window helper, the complete signature and return value are small enough for one table. A richer feature may need multiple API sections documenting objects, structs and methods separately.</p>
''' + code("C++ · illustrative API",'''namespace pluslib_extensions::feature_number_window_demo {
constexpr bool inWindow(double reading, double lower, double upper);
}''') +
table(["Parameter","Type / units","Meaning / constraints"],[
["<code>reading</code>","double, units of the measured quantity","Value being tested. A caller rejects invalid sensor state; NaN comparisons are false."],
["<code>lower</code>","double, same units as reading","Inclusive lower boundary. Must be ≤ upper for a valid interval."],
["<code>upper</code>","double, same units as reading","Inclusive upper boundary. Must be ≥ lower."],
["Return value","bool","True if ordered bounds include reading; false otherwise. No motion or global state." ]]) +
'''<p>Do not promise a behavior that your code does not implement. If a function accepts non-finite data or reversed limits, describe the actual observed outcome. In the example, there is no hidden hardware state, PID object, or controller to tune.</p>''') +
section("tuning","A calibration walkthrough for a simple setting",'''
<p>Suppose a fictional bench measurement uses an arbitrary numeric scale, and your test readings classify into below/inside/above a desired band. The numbers below are illustrative only; actual thresholds must come from measured data and the intended behavior.</p>
''' + table(["Illustrative reading","Expected classification","Why test it?"],[
["9.0","outside","Clearly below lower bound."],["10.0","inside","Exact lower boundary."],["14.0","inside","Interior point."],["20.0","inside","Exact upper boundary."],["21.0","outside","Clearly above upper bound."],["NaN or sensor error","invalid / false","Reject unavailable or invalid measurements; caller decides the safe response."]]) +
'''<ol><li>Measure representative valid and invalid conditions with the system appropriately disabled or supervised. Confirm units and data validity before classifying samples.</li><li>Select conservative lower and upper boundaries based on actual observed ranges, not the fictional values on this page.</li><li>Verify readings at, above, and below each threshold. Record the sensitivity to noise, distance/orientation or changing conditions when relevant.</li><li>Document how the caller reacts to an invalid reading. If the helper only produces a classification, do not imply it manages motors or system safety.</li><li>Repeat under relevant conditions; record units, test setup, date, and observed error. If the feature is deterministic pure math with no calibration, say so and replace this sequence with accuracy/edge-case verification.</li></ol>
''' + note("For more complex algorithms","Give each configuration field its own suggested starting range, unit/sign convention, measured adjustment process and troubleshooting symptom. A tuning guide should say which parameters to adjust first, which measurements or plots matter, how to test stability, what not to change simultaneously, and when to stop. Use the actual feature's documented API; don't invent universal gains or safety limits.")) +
section("template","Complete README template",code("Markdown · private feature README",'''# Your feature
Purpose, algorithm concept, and what this feature does not own.

## Compatibility and prerequisites
- Supported LemLib / PROS V5 kernels:
- Required features, if any:
- Conflicting features, if any:
- Hardware and timing assumptions:

## Installation and setup
- Generated public umbrella include:
- Actual namespace and API header:
- Explicit configuration and activation procedure:
- Minimal safe usage example:

## API reference
### Function or method name
Exact declaration from source.
- Parameters (type, units, range, defaults):
- Return value, error/invalid behavior:
- State, reentrancy, timing, cancellation:
- Example and expected result:

## Tuning & calibration
- Every adjustable field, units and valid range:
- How to measure and choose conservative initial values:
- Step-by-step adjustment and verification:
- Symptoms of settings that are too high/low or invalid:
- Representative edge conditions:
- Stop/disable conditions and safe failure behavior:
- If no tuning applies, explain why.

## Tests
- Host test commands and actual results:
- Actual V5 compile/link results for both kernels:
- Installation/dependency/removal checks:
- Hardware tests actually performed, if any:
- Known limitations and untested conditions:

## Credits and license
Original authors, upstream sources, required notices.''' ) +
'''<p>Keep the guide in <code>extensions/&lt;id&gt;/README.md</code>, UTF-8, nonempty, up to 64 KiB. The public SDK validator checks the README exists and has content, but cannot certify accuracy. The author and owner review the technical claims against the exact approved source.</p>''') +
section("review","Documentation review questions",'''
<ul><li>Can a developer find the right include and copy a safe minimal example into their project without guessing a namespace?</li><li>Does each parameter specify type, units and meaningful limits? Is the described default actually implemented?</li><li>Are setup, initialization, activation, stopping and error assumptions clear?</li><li>If the add-on requires another, does the recipe declare it? Are incompatibilities described without exposing them publicly?</li><li>Does test evidence distinguish measured real data from simulations and made-up examples?</li></ul><p>Do not post this actual feature guide publicly. Submit privately with source and tests using the <a href="submit.html">private review process</a>.</p>
'''))

page("operations","Install, update and roll back safely","Understand the user's project lifecycle and how independently optional packages preserve stock ownership. Learn the local version-update workflow for a contributor.",section("install","What users do after release",'''
<ol><li>Open the official Marketplace and unlock the protected feature catalog using their authorized credentials. Before successful authentication, the available production catalog must not be displayed.</li><li>Choose a supported existing vanilla LemLib V5 project; back it up and ensure the correct stock project template and toolchain.</li><li>Select the particular approved feature to install. Review the exact selected package and any automatically required native dependencies, or resolve conflicts by explicit choice. An unauthorized local SDK candidate cannot be installed from its scratch index.</li><li>Approve the intended transaction. Helpers install their own headers; native selections are composed into a matching archive and headers on demand. No firmware upload occurs.</li><li>Inspect changes, update includes only when necessary, explicitly use the documented API and locally clean/rebuild before physical use.</li></ol>
''' + note("The public SDK is not the installer","A candidate must be privately reviewed before it can become an approved encrypted package. Public SDK commands only create and verify local files in your development/staging directories.")) +
section("ownership","Ownership and safe removal",'''
<p>The official installer uses exact source identities, compatible selection rules and ownership records. A contributed package cannot replace user-owned files, touch arbitrary destinations, write a shared umbrella header directly or remove unrelated features. Native feature composition regenerates one matching stock-based profile from the selected sources.</p>
<div class="table-wrap" tabindex="0"><table><thead><tr><th scope="col">Operation</th><th scope="col">Expected behavior</th></tr></thead><tbody>
<tr><td>Install additional helper</td><td>Only its owned package files and necessary generated umbrella change.</td></tr>
<tr><td>Install additional native capability</td><td>Only the chosen native profile changes; unrelated helper versions stay pinned.</td></tr>
<tr><td>Attempt to remove prerequisite</td><td>Denied while another selected feature requires it.</td></tr>
<tr><td>Remove one feature</td><td>Only its owned files are removed and appropriate generated headers/archive rebuilt as needed.</td></tr>
<tr><td>Remove final native feature</td><td>Restore original verified stock library and headers.</td></tr>
<tr><td>Conflict or unexpected file changes</td><td>Stop and inspect rather than silently overwrite or uninstall something else.</td></tr>
</tbody></table></div>
<p>Use separate disposable tests to prove these expectations. A developer's SDK candidate is not authorized to alter an actual user's project or power on hardware.</p>
''') +
section("versions","Independently update an existing feature",'''
<p>Start from the same private source feature, not a new scaffold. Reproduce the bug or reason for your improvement, make a focused change, and update its tests and README. Choose the next semantically appropriate version. The public SDK cannot see the authoritative version history, so the owner must check the proposed version is still available and confirm actual compatibility.</p>
<p>For a tutorial update, preserve the old number-window pin from the fictional graph. Suppose a backward-compatible improvement adds a function or refines a documented edge case. Save changes and test again, then stage a new version:</p>
''' + code("Terminal · fictional independent 0.1.1 update",'''python3 scripts/feature_release.py add \\
  --index ../private-staging/filter-010/feature-manifest-v3.json \\
  --id number-window-demo --version 0.1.1 \\
  --source ../private-contribution/extensions/number-window-demo \\
  --out ../private-staging/window-011

python3 scripts/feature_release.py check \\
  --index ../private-staging/window-011/feature-manifest-v3.json \\
  --prior ../private-staging/filter-010/feature-manifest-v3.json \\
  --asset ../private-staging/window-010/number-window-demo-0.1.0.zip \\
  --asset ../private-staging/window-011/number-window-demo-0.1.1.zip \\
  --verify-tree ../private-contribution''') +
'''<p>The output contains both original and new records. The original archive must remain byte-identical, and unrelated pins remain unchanged. Don't manually change old hashes, retag an old archive, remove old rows, or silently change a feature kind. A real incompatible API change needs explicit owner review, a suitable new version, and updated documentation describing how to migrate safely.</p>''') +
section("release","How app and feature releases differ",'''
<p>Releasing compatible feature source updates the protected distribution catalog and encrypted package. It does not necessarily require a new Marketplace app release. An app release changes installer behavior, UI, compatibility or underlying contract; this is a separate owner-controlled workflow. Users should explicitly choose which installed features to update after authentication, review previews, and confirm any required changes.</p>
''') +
section("rollback","Rollback and recovery expectations",'''
<p>Keep a clean project backup or version control checkpoint before installation. Compare exact files if the transaction is interrupted. Use the official client's recover/remove/update procedures for that project and release, not a hand-edited ledger or copied archive from an unreviewed ZIP.</p>
<p>If a feature version cannot be restored safely, retain the user's edits, inspect the original version and documented cause, then recover in a disposable copy. Uninstall removes only owned files; never manually strip arbitrary headers that may belong to another feature or the robot. Confirm stock restoration through a real test fixture rather than claiming it from a successful package check.</p>
'''))

page("submit","Submit a feature privately","Send an actual contribution to the owner for secure review without exposing its source, identity, scope or dependencies publicly.",section("prepare","Prepare a complete review package",'''
<p>The contribution is your own private repository. Keep the public SDK checkout generic. You do not need access to the real Depot to send a new feature for review. Before sharing the review request, confirm the code is optional, thread/hardware behavior is explicit, documentation matches its API, and tests are accurately recorded.</p>
''' + code("Private review repository layout",'''private-submission-01/
  extensions/<your-private-id>/
    feature.json
    README.md
    files/
    tests/
  feature-manifest-v3.json    # local candidate only
  REVIEW.md                  # test report, limitations, credits''') +
'''<p>Never include protected catalog bytes, keys, passwords, real robot telemetry, unreleased other-feature source, unrelated robot project files, or build artifacts that disclose protected contents. Generated ZIPs need not be committed if the exact source and candidate record allow the reviewer to reproduce them.</p>''') +
section("create-repo","1. Create a neutral private GitHub repository",'''
<ol><li>Sign in to GitHub. Choose New repository, and select your own account as the owner.</li><li>Set a neutral non-revealing name such as <code>private-submission-01</code>. Do not put the actual feature name, algorithm, scope or ID in its name or description; the private repository slug can still appear in links, invitations and logs.</li><li>Select <strong>Private</strong> visibility. Verify the repository is marked Private before pushing anything.</li><li>If you want to push your existing local source checkout, create the new repository without an initial README so you do not need to overwrite unrelated remote history. If the repository already has commits, clone it and add your files instead.</li></ol>
''' + note("Public links are not private data containers","A private repository's contents are restricted, but a link pasted into a public issue can expose its URL slug. Use a neutral repo name and send the private collaborator invitation instead of publishing a revealing link.")) +
section("push","2. Commit only the intended source and evidence",'''
<p>For the fictional helper example above, copy the locally proposed candidate index into the root of the actual private submission before committing. In a real review substitute the actual private staged directory and neutral remote under your account. Write your own REVIEW.md using the template on the <a href="testing.html#evidence">testing page</a>, including constraints, test commands, limitations, credits and license.</p>
''' + code("Terminal · private contribution checkout",'''cp ../private-staging/window-010/feature-manifest-v3.json \\
  ../private-contribution/feature-manifest-v3.json
cd ../private-contribution
git init -b main
git add extensions/ feature-manifest-v3.json REVIEW.md
git diff --cached
git commit -m "Prepare private review submission"
git remote add origin https://github.com/YOUR-ACCOUNT/private-submission-01.git
git push -u origin main''') +
'''<p><code>REVIEW.md</code> must exist before running the git add command. Review all staged files carefully. You may instead create a feature branch and a private PR within your own repository to present a clean diff. Never push actual feature files to this public SDK repository or a public fork.</p>''') +
section("invite","3. Invite the official maintainer",'''
<ol><li>In the GitHub private repository, open <strong>Settings → Collaborators / Manage access</strong> (repository settings may have slightly different labels).</li><li>Choose Add people. Search the exact account <code>Official-3796B</code>, confirm it is the intended maintainer account, choose the minimum review access your GitHub account supports and send the invitation.</li><li>Verify the invitation is pending or accepted in the repository's access list. Keep implementation and test discussion in that private repository.</li></ol>
<p>Do not invite an unverified username. Access to this private submission is for review; it does not approve a production release and does not grant you access to other private source repositories.</p>''') +
section("generic-issue","4. Create a generic public review-request issue",'''
<p>Go to the <a href="''' + REPO + '''/issues/new/choose">public SDK's new-issue form</a>, select Request private feature review, and keep the title and body neutral. The issue notifies the owner that a private invitation is ready; it is publicly visible to everyone.</p>
''' + code("Public issue example · safe generic text",'''Title: Private contribution review request
GitHub account: YOUR-ACCOUNT
Summary: Private review ready; invitation sent.''') +
note("Do not describe the actual feature publicly","No real feature name, ID, algorithm, purpose, code, private catalog excerpt, archive, proof hash, credential, revealing link or confidential test log should appear in the public issue. Keep those details in the private repo. The invitation is the preferred means of locating it.",True)) +
section("review","5. What the owner reviews",'''
<ul><li>Actual source and namespace ownership, optional activation and API documentation including feature-specific tuning.</li><li>License and authorship, exact deterministic archive bytes, accurate version record and private compatibility graph.</li><li>Host tests, required ARM kernel compile/link and clean install/update/removal checks, including denial of invalid selections. Hardware claims are reviewed only if the tests were actually performed.</li><li>Whether the proposed ID/version collides with anything in the private catalog. If renaming or changing the version is needed, regenerate and re-review exact source and hashes.</li><li>Any unresolved security, compatibility, performance, failure or safety considerations, communicating feedback in the private workspace.</li></ul>
<p>Normal contributors do not merge around owner review. If the source is accepted, the owner imports the exact approved commit or patch privately, preserves credits and prepares the protected feature documentation. The owner alone reconciles the authoritative record, encrypts package/catalog contents and publishes through the official channel.</p>
''') +
section("after","6. After approval",'''
<p>The Marketplace discovers the owner-approved new version after successful authentication and catalog refresh. The feature remains optional; the user selects it and the appropriate enabled prerequisites. A compatible ordinary new feature does not require a release of a new Marketplace app. The generic public issue may be closed with a short acknowledgement of private review, without revealing protected implementation details.</p>
''' + note("Already a private Depot collaborator?","Use a separate branch and private PR in the authorized source repository instead. Do not remove the review requirement, publish directly or grant yourself additional access. Public tooling changes are a different contribution workflow.")))

page("faq","Troubleshooting and SDK contributions","Common development errors, privacy questions and how to improve the generic tooling itself.",section("problems","If an SDK command fails",table(["Error or symptom","What to check"],[
["Use an empty scaffold directory","A feature scaffold target exists and contains files. Choose a new ID/output folder; do not overwrite existing source."],
["Invalid or reserved feature ID","Use lowercase ASCII, a leading letter, single dashes and an ID ≤40 chars. Request a real private collision check separately."],
["Unsupported recipe field / entry path","Restore the generated exact metadata fields. Don't modify recipe header paths, compatibility lists or kind."],
["Missing isolated API header","Verify <code>files/</code> relative layout and the feature's own <code>api.hpp</code> exists."],
["Feature writes outside its isolated directory","Move source into the allowed package-owned directories. Tests and docs remain outside files/."],
["No matching ZIP pin or checksum mismatch","Verify filename ID/version and check against the same candidate index. Rebuild from exact source; don't edit hash fields."],
["Prior local record removed/changed","Use a strictly newer version and keep all historical records. Don't publish a replacement byte sequence under an old version."],
["Missing locally indexed feature directory","<code>--verify-tree</code> needs every current feature listed in that local index and no unrelated folder."],
["Unresolved relationships","Include all fictional dependencies in the local index. If an actual relation is known only privately, use <code>--allow-external</code> for private owner validation."],
["Selected feature requires another / conflicts","Correct the local selection rather than forcing it. Confirm both invalid selection orderings fail."],
["Bad source ZIP inventory / checksum","Reject the archive. Generate from known approved source; do not extract or force-install unverified data."],
["C++ undefined reference","Ensure the native declaration matches its definition and the actual .cpp file is compiled/linked. Use the real package namespace."],
["Project edited outside installer","Stop. Keep user changes and inspect a disposable copy. Do not bypass the ownership ledger or write arbitrary files."],
["App shows locked catalog","Expected until an authorized password unlocks the encrypted catalog. The public SDK does not retrieve or decrypt official package metadata."]])) +
section("privacy","Privacy and release questions",'''
<h3>Can anyone read this developer site and build their own feature?</h3><p>Yes. The SDK, its guides and fictional tutorial code are public. Anyone can scaffold and validate an isolated local feature without access to the team's existing source or credentials.</p>
<h3>Why is the starter index empty?</h3><p>The actual catalog and feature details belong to protected distribution. The empty example teaches local packaging without exposing historical package names or metadata.</p>
<h3>Can I publish a real feature directly using add?</h3><p>No. <code>add</code> only creates a local candidate archive and index. Authorized owner review and encrypted publication are required for official distribution. Never publish your private candidate or actual identities to this public repo.</p>
<h3>Can I depend on a private feature?</h3><p>If you are authorized to know its identity, document that dependency privately. External relationships can be marked unresolved in a local candidate, but the owner must validate real compatibility before release.</p>
<h3>Do I need a password, PROS CLI or robot for the public SDK?</h3><p>No password or PROS CLI is needed to scaffold/check a local candidate. No robot is required for host tests or packaging. ARM compile/link requires a supported compiler and exact test project headers. Authorized real installation and hardware testing are separate operations.</p>
<h3>How much physical validation is needed?</h3><p>It depends on behavior. Pure mathematical utilities can demonstrate host and firmware compatibility without physical actuation; real hardware-dependent controllers need appropriately supervised, representative tests and accurate limitations.</p>
<h3>Will a feature app update automatically alter my projects?</h3><p>No. Users select the relevant packages and approve changes. A new compatible protected feature can release independently of the desktop application.</p>
''') +
section("sdk-pr","Contribute to the public SDK itself",'''
<p>The public repository accepts ordinary issues or PRs containing generic SDK improvements: validators, safer scaffold templates, documentation corrections, accessibility improvements and tests with fictional examples. Do not include an actual feature contribution in that PR.</p>
<ol><li>Fork or branch the public SDK repository.</li><li>Focus on one generic tooling or documentation change; keep production metadata and private source out.</li><li>Run <code>python3 -m unittest discover -s tests -v</code>. If modifying this website, rebuild the static Pages output with <code>python3 scripts/build_docs.py</code> and run the site checks.</li><li>Open a normal public PR with a concise description, test results and limitations. The owner reviews the change before it enters the SDK.</li></ol>
<p>Real feature submissions instead use the <a href="submit.html">private contribution workflow</a>.</p>
''') +
section("reference","Public reference files",'''
<ul><li><a href="''' + REPO + '''">Developer SDK repository</a></li><li><a href="''' + RELEASE + '''">SDK release ZIP and checksums</a></li><li><a href="''' + REPO + '''/blob/main/CONTRIBUTING.md">Contributor guide source</a></li><li><a href="''' + REPO + '''/blob/main/docs/SCHEMA.md">Schema reference source</a></li><li><a href="''' + REPO + '''/blob/main/docs/TUTORIAL.md">Fictional tutorial source</a></li></ul>
'''))

page("simulation","Develop a SIM adapter","Every new or updated add-on must include a compatible deterministic simulation adapter pinned to its exact C++ package.",
section("workflow","Required workflow", """
<p>Build and validate your native C++ feature first. Then add an independently versioned WebAssembly adapter so AERO Addons SIM can interpret its supported literal calls. The actual adapter candidate is private, not part of the public SDK or native ZIP. The maintainer must review both before release.</p>
<p><a href="SIMULATION.md">Preview adapter reference</a> · <a href="native-runtime.html">Full C++ runtime proof guide</a></p>
<h3>Two separate proofs</h3><p>Keep the version-pinned Wasm preview sidecar. Also submit a private native test project which calls the actual C++ API through its umbrella header and measures at least two results, including a boundary or failure case. Use <code>scripts/native_case.py check simulator/native-example/case.json</code> for the fictional example. This command validates the case; the private maintainer gate must compile, link and execute the selected source package in the isolated full-C++ simulator and verify its outputs before publishing.</p>
""") +
section("descriptor","Descriptor and bounded ABI", """
<p>Use <code>schema_version: 1</code>, <code>mode: "wasm"</code>, the exact feature ID, declared numeric/boolean config and unique literal command bindings. Each binding declares exported function, ordered literal args, config and optional pose/time context. All inputs are f64 (boolean 0/1). At most 16 inputs; return one finite f64 scalar or a Wasm multi-value triple (left/right commands ±127, integer 0–5000 ms duration).</p>
<p>Wasm must have no imports, no WASI, no start function, and use deterministic bounded behavior; runtime uses a fresh instance, fuel/memory/recursion limits. The SDK example is fictional, not a protected feature. Native names reserved by the motion parser cannot be overridden.</p>
""") +
section("validation","Validate and pack the adapter", code("Local private worktree", """
python3 scripts/simulation_release.py check --manifest descriptor.json --wasm adapter.wasm
python3 scripts/simulation_release.py pack --manifest descriptor.json --wasm adapter.wasm --feature-version 1.0.0 --feature-sha256 REVIEWED_ZIP_SHA256 --simulation-version 1.0.0 --out ../private-simulation-candidate
python3 scripts/simulation_release.py submission-check --feature-index ../private-staging/feature/feature-manifest-v3.json --feature-zip ../private-staging/feature/feature-id-1.0.0.zip --feature-id feature-id --feature-version 1.0.0 --simulation-candidate ../private-simulation-candidate
""") + """
<p>Replace the placeholder with the actual reviewed feature archive SHA-256. The resulting private <code>candidate.json</code> and <code>simulation.zip</code> identify the independently versioned adapter, pinned to exact feature bytes. The final submission-check is mandatory and fails if the native ZIP version/hash or adapter is missing or mismatched. SDK preflight does not execute Wasm; actual runtime and functional tests are mandatory. See the <a href="SIMULATION.md">complete guide</a> for descriptor table, WebAssembly sample and integration.</p>
""") +
section("release","Private review and encrypted release","""
<p>Submit both native and adapter candidates with tests, source/build procedure, licenses and API/tuning docs via the <a href="submit.html">private submission route</a>. The maintainer authenticates original feature catalog, checks archive inventory and exact version/hash, tests bounded runtime behavior, then seals a separate append-only adapter catalog and encrypted packages. No actual feature name, payload, catalog or password belongs in the public SDK.</p>
<p>Authorized clients discover authenticated adapters through the encrypted Depot without requiring an app release for schema-compatible additions. Missing or unsupported simulation compatibility is a release blocker for new contributions; no arbitrary native code or untrusted Wasm runs.</p>
"""))

page("native-runtime","Prove real C++ runtime compatibility","Test your actual optional robot C++ source in the isolated full runtime, separately from the lightweight preview adapter.",
section("deliverables","Two separate proofs", """<p>Supply the source ZIP and the fixed, version-pinned preview adapter described in <a href="simulation.html">Required SIM adapter</a>. In addition, supply a small private native C++ case that calls the actual installed feature, with verifiable measurements of its behavior. Do not reimplement the algorithm in the fixture or use a fake scalar answer.</p>""") +
section("author","Create your test case", """<ol><li>Complete and locally build the isolated feature, including its headers, source and API guide.</li><li>Copy the <a href="../simulator/native-example/case.json">fictional native case</a> to <code>native-candidates/&lt;feature-id&gt;/&lt;feature-version&gt;/case.json</code> within the private candidate checkout.</li><li>Set the exact feature ID and version. Provide <code>files</code> with <code>src/main.cpp</code>, ordinary <code>void autonomous()</code> and any additional <code>src/</code> or <code>include/</code> files. Select real headers and call the feature's actual public C++ functions.</li><li>Configure simulated hardware in <code>config</code> (units and ports must agree with the code). Use a field package or <code>null</code> for the default. A pure computation may need no devices.</li><li>Print one measured <code>AERO_PROOF</code> value per observation, using a unique label. Declare at least two expected measurements, one nominal and one boundary, failure or recovery check. Include absolute tolerance and explain units.</li></ol>""" + code("Example: a measured return", """
// This is a fictional API call. Substitute your actual feature implementation.
const double measured = fictional_feature::measure(sample);
std::printf("AERO_PROOF nominal %.6f\\n", measured);
std::fflush(stdout);
""") + code("Check case structure", """
python3 scripts/native_case.py check simulator/native-example/case.json
""") + note("Structure is not behavior", "The offline checker validates the case shape and declared measurements. Actual compilation, linkage, sensor behavior and measured results must be verified by the trusted private runtime before publication.")) +
section("verify","Maintainer: native verification", code("Generate a pinned request", """
python3 scripts/native_case.py request case.json --index feature-manifest-v3.json --out request.json
""") + """<p>Use the trusted private SIM runtime to regenerate and authenticate the exact reviewed package, resolve prerequisites and conflicts, compile the real source and test project into the isolated guest, and capture an actual report. Never accept an uploaded contributor report as proof. Use the checker to confirm expected measurements:</p>""" + code("Check measured output", """
python3 scripts/native_case.py verify case.json report.json
""") + """<p>Reject missing, duplicate, truncated or nonfinite observations, wrong runtime mode or out-of-tolerance results. Review that a deliberately wrong implementation would fail. Preserve immutable source hashes and versioned fixtures.</p>""") +
section("limits","Privacy and hardware limits", """<p>Submit real feature sources and cases <a href="submit.html">privately</a>. The public SDK is generic and contains no official package metadata or secrets. Native C++ runs against supported virtual hardware and a bounded sandbox, not physical firmware. If your add-on requires an unsupported device or guest capability, extend and verify the simulator before claiming compatibility. Do not substitute a zero-returning stub or a hardcoded output. Physical calibration, safe practice and tournament rules remain separate.</p><p><a href="NATIVE-RUNTIME.md">Read the full Markdown reference</a> or continue to <a href="testing.html">testing</a>.</p>"""))

page("robot-rig","Expose a feature in Robot Rig","Generate real, reviewable C++ from authenticated feature settings instead of asking every robot programmer to reproduce initialization.",
section("declare","Describe your feature", """<p>Ship the optional comment-only <code>rig_codegen.hpp</code> beside your isolated API header inside the ordinary versioned C++ package. Its JSON lists finite numeric or Boolean fields, objects and ordered setup calls; it is not a script. A stateless feature does not need a dummy object.</p>""") +
section("fields","Choose fields, objects and initialization", """<p>Set <code>schema</code> to 1, and match <code>feature_id</code> and <code>version</code> exactly. Define up to 32 typed fields, 32 objects and 32 ordered setup calls. Each constructor or method argument is <code>{"field":"yourKey"}</code>; arbitrary expressions, external paths and host scripts are not allowed. Labels carry units; a numeric field can be a gain or offset but is not an arbitrary hardware reference. Field keys and feature IDs must also be safe .aero project keys, so reserved names (such as <code>constructor</code>, <code>prototype</code> or <code>password</code>) are rejected case-insensitively. See the complete list in the Rig tutorial.</p><p>The fictional helper constructs a threshold window from a number, then explicitly applies its enabled flag. Its default minimum is 2; the test Rig overrides it to 5. Reading 6 must pass and reading 4 must fail. Missing either the override or the init call changes these observations.</p>""")+
section("placement","Which Robot Rig section does my feature affect?",table(
["Section","Single source of truth","When to contribute"],
[["Devices","Registers the real devices, ports, orientations and offsets once.","Do not invent a second port registry inside the feature."],
 ["Chassis","Constructs the LemLib drivetrain and odometry from those existing devices.","Do not reconstruct the chassis inside the add-on."],
 ["Localization","One active pose method. Odometry alone is available in a clean project.","Declare localization_methods only if this package offers a method; installing it does not activate it."],
 ["Optional Configs","Per-feature settings for authenticated selected packages.","Declare requires_config independently of localization. A configurable helper need not own pose."]])) +
section("provider","Add a localization provider without changing the app", """<p>For SIM 0.4, add optional <code>requires_config</code> and/or <code>localization_methods</code> to the existing schema-1 descriptor. New compatible descriptors are discovered from the selected, authenticated pin. Do not upload a list of real feature names or method labels to a public catalog. Mark the minimum compatible SIM in your guide: old strict clients may reject the extended descriptor.</p>""" + code("Configuration fragment · fictional", """{
  "requires_config": true,
  "localization_methods": [{
    "id": "beacon-offset-demo-snap",
    "label": "Beacon X correction (demo)",
    "mode": "native-only",
    "initialize": [{"object":"beacon","method":"enable","args":[]}]
  }]
}""") + """<p>This is a fragment: supply the required identity, fields, objects and unconditional initialization too. <code>requires_config</code> defaults to whether the package has fields. Explicit false may not hide fields; true may be used even when a separate documented setup is required. Accept zero to eight distinct method IDs. A method ID is the feature ID or begins with that ID plus a hyphen: lowercase hyphen-separated ASCII components, at most 80 characters. Odometry is reserved. The label is 1–80 printable ASCII characters, not all spaces. Each method may run up to 32 typed initialization calls, only when selected. Keep activation out of unconditional init and constructors.</p>
<p>The preview model must actually match the estimator. Supported labels for the model are <code>wall-reset</code>, <code>ekf</code>, <code>mcl</code> and <code>native-only</code>. The last one permits native C++; the guarded preview reports that it uses odometry only, not this estimator. Unknown strings are rejected. An add-on cannot add a brand-new physics primitive simply by naming one. Distinguish the one runtime selection from package-level dependencies and install conflicts.</p>""")+
section("provider-example","Try the fictional beacon offset example", """<p>Follow the <a href="https://github.com/Official-3796B/AERO-Addons-Developer-SDK/tree/main/simulator/rig-localization-example">complete provider, implementation and two cases</a>. The example corrects a supplied X measurement by a signed offset. It has no actual positioning sensor. It stays inactive until selected.</p>""" + code("Terminal · from the SDK root", """python3 scripts/rig_codegen.py simulator/rig-localization-example/feature/files/include/pluslib_extensions/beacon-offset-demo/rig_codegen.hpp --id beacon-offset-demo --version 0.1.0
python3 scripts/feature_release.py add --id beacon-offset-demo --version 0.1.0 --source simulator/rig-localization-example/feature --out beacon-stage
python3 scripts/feature_release.py check --index beacon-stage/feature-manifest-v3.json --asset beacon-stage/beacon-offset-demo-0.1.0.zip
python3 scripts/native_case.py check simulator/rig-localization-example/case.json
python3 scripts/native_case.py check simulator/rig-localization-example/odometry-case.json""") + """<ol><li>With no package selected, expect odometry only. Configure your physical devices and chassis once.</li><li>After the private maintainer verifies and publishes the feature, select its exact pin. Set the fictional offset to +3 in under Optional Configs. The saved override is in <code>config.rig_codegen.features</code>.</li><li>In Localization choose the demo provider. The project records the method ID in <code>config.rig_codegen.localization_choice</code>, not its display label.</li><li>With X estimate 10 in and measurement 20 in, the selected provider must be active and return 23. Switch back to odometry, with the same package and offset: it must be inactive and return the original 10. Submit <code>case.json</code> for the first method, <code>odometry-case.json</code> for the inactive control, and <code>method-&lt;id&gt;.json</code> for each remaining method. Keep the same user code and inputs; demonstrate a distinct numeric result with non-overlapping tolerances. Test the cases in generated native C++, not just in a schema parser. This proves conditional activation, not physical accuracy.</li><li>Remove the package and check the option disappears. Restore a missing exact pin or select odometry explicitly; do not silently substitute an unrelated method. For a new release, append new pins. Do not edit a previous ZIP.</li></ol>""")+
section("generated-modules","Know where each line of C++ goes",table(["File","Role"],
[["<code>src/robot_config.cpp</code>","Physical device definitions and bindings."],["<code>src/chassis_config.cpp</code>","LemLib chassis, gains and base odometry."],["<code>src/depot_config.cpp</code>","Selected add-on objects, settings and selected localizer setup."],["<code>src/main.cpp</code>","Robot lifecycle and your own functions."],["<code>src/autos.cpp</code>","Your autonomous routine."]]) + """<p>All five are editable; extra headers provide declarations. The first three are generator-owned configuration files, so review regeneration before replacing your edits. Main and autos are seeded once. Never supply a replacement generated module in a verification case.</p>""")+
section("commands","Build and validate", code("From the public SDK root", """python3 scripts/feature_release.py add --id number-window-demo --version 0.1.0 --source simulator/rig-example/feature --out rig-stage
python3 scripts/feature_release.py check --index rig-stage/feature-manifest-v3.json --asset rig-stage/number-window-demo-0.1.0.zip
python3 scripts/native_case.py check simulator/rig-example/case.json""") + """<p>These checks do not execute the contributor's program. Submit privately, pin the exact ZIP, then run the generated behavioral case. Never retrofit older source ZIPs or substitute a local test result for verification.</p>""")+
section("workflow","Use the selected feature", """<ol><li>Unlock the SIM and select the exact installed feature. Its authenticated contract supplies labels and defaults.</li><li>Set the values in Robot Rig, preview the managed C++, and generate it. Keep hand-written motion in your autonomous, not in managed source.</li><li>Include <code>robot.hpp</code> in <code>src/autos.cpp</code>. For this example, <code>robot::aero_features::number_window_demo::window</code> is the object configured by the generated code.</li><li>Change one field, regenerate, and verify that the C++ definition or initialization changes, but user code remains intact.</li></ol>""")+
section("walkthrough","Build and try the fictional example", """<p>The <a href="RIG-CODEGEN.md">full Robot Rig tutorial</a> covers the exact descriptor shape, both source layouts, the build/check commands, saved overrides, and the user-owned autonomous. The fictional threshold example fails if its setup call or custom value is missing.</p><p>Start from the <a href="https://github.com/Official-3796B/AERO-Addons-Developer-SDK/blob/main/simulator/rig-example/feature/files/include/pluslib_extensions/number-window-demo/rig_codegen.hpp">complete declaration</a> and <a href="https://github.com/Official-3796B/AERO-Addons-Developer-SDK/blob/main/simulator/rig-example/case.json">behavior case</a>.</p>""") +
section("proof","Prove the emitted program", """<p>With <code>generate_rig: true</code> the private case supplies <code>src/autos.cpp</code>, not a replacement main. Validate declarations, exercise the actual generated program in the isolated guest, and compile/link the same output for the two supported ARM kernels. A schema pass, hardcoded expected output or a screenshot is not a behavior test. Keep real sources in <a href="submit.html">private review</a>.</p>"""))
GROUPS = [
    ("Start here", [("index","Overview"),("setup","Set up tools"),("architecture","Architecture & ownership")]),
    ("Build a feature", [("helper","Header-only helper"),("native","Compiled native add-on"),("simulation","Required SIM adapter"),("native-runtime","Native C++ runtime proof"),("robot-rig","Robot Rig → generated C++"),("package","SDK commands & schema"),("relationships","Dependencies & conflicts")]),
    ("Prove & deliver", [("testing","Test on host and VEX"),("feature-docs","API & tuning guides"),("operations","Install, update, rollback"),("submit","Private submission")]),
    ("Reference", [("faq","FAQ & troubleshooting")])
]
ORDER = [key for _, rows in GROUPS for key, _ in rows]
LABELS = {key: label for _, rows in GROUPS for key, label in rows}


def nav(current):
    return "".join("<p class='nav-heading'>" + escape(group) + "</p>" + "".join(
        f'<a class="nav-item" href="{key}.html"' + (' aria-current="page"' if key == current else '') +
        f'>{escape(label)}</a>' for key,label in rows) for group,rows in GROUPS)


def render(key):
    title, description, body = PAGES[key]
    idx=ORDER.index(key)
    toc=''.join(f'<a href="#{anchor}">{escape(unescape(label))}</a>' for anchor,label in re.findall(r'<h2 id="([a-z0-9-]+)">(.*?)</h2>',body))
    pages=''
    if idx:
        prev=ORDER[idx-1]; pages+=f'<a href="{prev}.html"><small>Previous</small>{escape(LABELS[prev])}</a>'
    if idx<len(ORDER)-1:
        nxt=ORDER[idx+1]; pages+=f'<a class="next" href="{nxt}.html"><small>Next</small>{escape(LABELS[nxt])}</a>'
    nav_html=nav(key)
    return f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<meta name="description" content="{escape(description)}">
<meta name="referrer" content="no-referrer">
<title>{escape(title)} · AERO Addons Developer SDK</title>
<link rel="icon" type="image/svg+xml" href="assets/mark.svg">
<link rel="stylesheet" href="assets/sdk.css">
<script defer src="assets/sdk.js"></script>
</head><body>
<a class="skip" href="#main">Skip to main content</a>
<header class="site-header"><a class="brand" href="index.html"><img class="brand-mark" src="assets/mark.svg" width="33" height="33" alt=""><span class="brand-text">AERO Addons<span>Developer SDK</span></span></a><div class="header-actions"><a class="repo-link" href="{REPO}">GitHub</a><a class="download" href="{RELEASE}">Download SDK</a></div></header>
<details class="mobile-nav"><summary>Documentation · {escape(LABELS[key])}</summary><nav aria-label="Mobile documentation">{nav_html}</nav></details>
<div class="site-layout">
<aside class="sidebar"><nav aria-label="Documentation">{nav_html}</nav><p class="sidebar-note">Public development tools · fictional examples only.<br><br>Bird’s Aren’t Real<br>RECF Team 3796B</p></aside>
<main id="main" tabindex="-1">
<article>
<div class="breadcrumb"><a href="index.html">Developer SDK</a><span aria-hidden="true">/</span>{escape(LABELS[key])}</div>
<h1>{escape(title)}</h1><p class="lede">{escape(description)}</p>
<details class="mobile-toc"><summary>On this page</summary><nav aria-label="Sections">{toc}</nav></details>
{body}
<nav class="page-nav" aria-label="Previous and next pages">{pages}</nav>
<footer class="site-footer">Maintained by Bird’s Aren’t Real (RECF Team 3796B). Independent project, not endorsed by LemLib, VEX, PROS or RECF. <a href="{REPO}/blob/main/LICENSE">MIT license</a>.</footer>
</article></main>
<aside class="toc" aria-label="On this page"><p class="toc-title">On this page</p>{toc}</aside>
</div></body></html>
'''


def main():
    assert set(PAGES) == set(ORDER), "Page content and navigation differ."
    for key in ORDER:
        (DEST/f"{key}.html").write_text(render(key), encoding="utf-8")
    print(f"Built {len(ORDER)} public documentation pages.")

if __name__=="__main__":
    main()
