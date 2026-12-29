# A complete fictional feature tutorial

The following demonstration implements a number-window check and a sample-mean calculation. They are deliberately simple fictional examples, not copies or names of any protected production algorithms. Don't submit them unchanged as real features.

The SDK needs Python 3.9+ and Git. A host C++17 compiler is useful for running standalone test examples. For Windows, use Git Bash and substitute `py -3` for `python3` if needed. Run commands from the public SDK checkout, not the actual robot.

## 1. Create the first local helper

```sh
python3 scripts/feature_release.py init \
  --id number-window-demo --kind helper \
  --name "Number Window (fictional)" \
  --description "Checks whether a number is inside an inclusive interval." \
  --out ../private-contribution/extensions/number-window-demo
```

Open `../private-contribution/extensions/number-window-demo/files/include/pluslib_extensions/number-window-demo/api.hpp`, replace the scaffold with this illustration:

```cpp
#pragma once
namespace pluslib_extensions::feature_number_window_demo {
constexpr bool inWindow(double reading, double lower, double upper) {
    return lower <= upper && lower <= reading && reading <= upper;
}
}
```

The helper returns true when the input lies within inclusive ordered bounds. It has no hardware ownership, background tasks or configuration side effects. Write this exact API and test procedure in the feature README, including invalid ranges and non-finite values.

A representative unit test (save outside files/):

```cpp
#include "pluslib_extensions/number-window-demo/api.hpp"
using pluslib_extensions::feature_number_window_demo::inWindow;
static_assert(inWindow(15, 10, 20));
static_assert(inWindow(10, 10, 20));
static_assert(inWindow(20, 10, 20));
static_assert(!inWindow(21, 10, 20));
static_assert(!inWindow(10, 20, 10));
int main() {}
```

Compile with your host C++ compiler using the helper's `files/include/` as an include directory, then run the program. A robot example after authorized installation uses only the generated umbrella:

```cpp
#include "pluslib_extensions/api.hpp"
// After explicit configuration in your own code:
bool inRange = pluslib_extensions::feature_number_window_demo::inWindow(15, 10, 20);
```

The bounds have the same units as the measured number. There is no controller to tune. Choose bounds from actual expected values, verify readings at and beyond both endpoints, ensure non-finite/error conditions are handled by your caller, and avoid interpreting this demonstration as a motor safety guarantee.

## 2. Make and verify the local package

```sh
python3 scripts/feature_release.py add \
  --index feature-manifest-v3.json \
  --id number-window-demo --version 0.1.0 \
  --source ../private-contribution/extensions/number-window-demo \
  --out ../private-staging/window-010

python3 scripts/feature_release.py check \
  --index ../private-staging/window-010/feature-manifest-v3.json \
  --prior feature-manifest-v3.json \
  --asset ../private-staging/window-010/number-window-demo-0.1.0.zip \
  --verify-tree ../private-contribution
```

A ZIP and candidate JSON are produced only under your private staging directory. The output reports verification and exact asset hashes. Repeat into a fresh output folder and compare bytes; the artifacts must be identical. This is not a publish command.

## 3. Create a compiled native feature

```sh
python3 scripts/feature_release.py init \
  --id sample-mean-demo --kind native-additive \
  --name "Sample Mean (fictional)" \
  --description "Returns the arithmetic mean of two numbers." \
  --out ../private-contribution/extensions/sample-mean-demo
```

Change its entry header and implementation (they are in `files/overlay/sample-mean-demo/include/pluslib/addons/sample-mean-demo/api.hpp` and `files/overlay/sample-mean-demo/src/lemlib/addons/sample-mean-demo/midpoint.cpp`). Filenames may be changed within the isolated source paths, so you can rename midpoint.cpp to mean.cpp.

Header:

```cpp
#pragma once
namespace lemlib::addons::feature_sample_mean_demo {
double mean(double first, double second);
}
```

Source:

```cpp
#include "pluslib/addons/sample-mean-demo/api.hpp"
namespace lemlib::addons::feature_sample_mean_demo {
double mean(double first, double second) {
    return first / 2.0 + second / 2.0;
}
}
```

Package-level test includes its actual entry and asserts expected outputs, with this source file linked. After installation, end users use:

```cpp
#include "pluslib/api.hpp"
double result = pluslib::addons::feature_sample_mean_demo::mean(4.0, 8.0);
```

This is pure math, no tuning or hardware. State allowed input precision/units and handling of non-finite readings. For real native features, host tests must be supplemented with actual matching LemLib header and Arm compile/link tests against both supported kernels. Do not redefine the `pluslib` namespace.

Build a local candidate beside the helper:

```sh
python3 scripts/feature_release.py add \
  --index ../private-staging/window-010/feature-manifest-v3.json \
  --id sample-mean-demo --version 0.1.0 \
  --source ../private-contribution/extensions/sample-mean-demo \
  --out ../private-staging/mean-010

python3 scripts/feature_release.py check \
  --index ../private-staging/mean-010/feature-manifest-v3.json \
  --prior ../private-staging/window-010/feature-manifest-v3.json \
  --asset ../private-staging/mean-010/sample-mean-demo-0.1.0.zip \
  --verify-tree ../private-contribution
```

## 4. Relationships between hypothetical features

Create a second independent compiled feature to serve as a fictional incompatible alternative. Then create a third compiled feature that depends on the original native example and conflicts with the alternative. The test graph is entirely fictional.

```sh
python3 scripts/feature_release.py init \
  --id alternate-demo --kind native-additive \
  --name "Alternate (fictional)" \
  --description "A fictional second native feature for conflict testing." \
  --out ../private-contribution/extensions/alternate-demo
python3 scripts/feature_release.py add \
  --index ../private-staging/mean-010/feature-manifest-v3.json \
  --id alternate-demo --version 0.1.0 \
  --source ../private-contribution/extensions/alternate-demo \
  --out ../private-staging/alternate-010
```

```sh
python3 scripts/feature_release.py init \
  --id sample-filter-demo --kind native-additive \
  --name "Sample Filter (fictional)" \
  --description "Demonstrates declaring a dependency." \
  --requires sample-mean-demo \
  --conflicts alternate-demo \
  --out ../private-contribution/extensions/sample-filter-demo

python3 scripts/feature_release.py add \
  --index ../private-staging/alternate-010/feature-manifest-v3.json \
  --id sample-filter-demo --version 0.1.0 \
  --source ../private-contribution/extensions/sample-filter-demo \
  --out ../private-staging/filter-010
```

This exercise deliberately declares a fabricated conflict to demonstrate validation, not a real requirement. The filter scaffold itself is placeholder code and must not be submitted unchanged. Native prerequisites must be native, not helper IDs.

This selection should pass:

```sh
python3 scripts/feature_release.py check \
  --index ../private-staging/filter-010/feature-manifest-v3.json \
  --select sample-filter-demo:0.1.0 --select sample-mean-demo:0.1.0
```

This one should fail (missing prerequisite):

```sh
python3 scripts/feature_release.py check \
  --index ../private-staging/filter-010/feature-manifest-v3.json \
  --select sample-filter-demo:0.1.0
```

This one should fail (explicit conflict):

```sh
python3 scripts/feature_release.py check \
  --index ../private-staging/filter-010/feature-manifest-v3.json \
  --select sample-mean-demo:0.1.0 --select alternate-demo:0.1.0 --select sample-filter-demo:0.1.0
```

If an actual relationship ID is not present in the public local candidate index, use `--allow-external` when building/checking for private review. That only acknowledges the incomplete graph. Never invent fake production IDs or publish actual protected metadata; the owner must validate every actual relationship.

## 5. Update independently

After adding a backward-compatible function or fix to the helper, revise tests and documentation. Use a new version instead of changing 0.1.0:

```sh
python3 scripts/feature_release.py add \
  --index ../private-staging/filter-010/feature-manifest-v3.json \
  --id number-window-demo --version 0.1.1 \
  --source ../private-contribution/extensions/number-window-demo \
  --out ../private-staging/window-011

python3 scripts/feature_release.py check \
  --index ../private-staging/window-011/feature-manifest-v3.json \
  --prior ../private-staging/filter-010/feature-manifest-v3.json \
  --asset ../private-staging/window-010/number-window-demo-0.1.0.zip \
  --asset ../private-staging/window-011/number-window-demo-0.1.1.zip \
  --verify-tree ../private-contribution
```

The original 0.1.0 record and ZIP remain valid, and unrelated feature pins are unchanged. If the owner merges a real compatible feature update, its package can update independently of the app.

## 6. Submit a real feature (not this example)

Follow the [private submission and review procedure](../CONTRIBUTING.md#private-submission-and-review). Make a private repo with your own new feature directory, private candidate record, documentation, authorship/license and test evidence. Invite the Official-3796B maintainer and open the generic public review-request issue without posting actual code or private names. The authorized maintainer resolves production collisions/dependencies, reviews source and publishes only encrypted artifacts after verification.

The developer SDK does not install your candidate, modify a robot project, execute an unpublished feature automatically, or publish anything. It is a public offline development tool independent from the real encrypted catalog.
