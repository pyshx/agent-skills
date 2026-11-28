# Swift

Linter: `swiftlint lint --reporter json --quiet` with one `--only-rule` per rule below, which runs opt-in rules without a config edit. Not installed where this was written, so the command comes from the CLI source (https://raw.githubusercontent.com/realm/SwiftLint/main/Source/swiftlint/Common/LintOrAnalyzeArguments.swift), not from a run. Analyzer rules (`unused_declaration`, `unused_import`) need `swiftlint analyze` with a build log; the scanner does not run them. Rule pages: https://realm.github.io/SwiftLint/rule-directory.html.

| Rule | Catches | Check |
|---|---|---|
| force_try, force_cast, force_unwrapping | `try!`, `as!`, `!` | 2 |
| unhandled_throwing_task | a throwing `Task {}` whose errors vanish | 2 |
| discarded_notification_center_observer | observer token discarded | 2 |
| no_empty_block | empty `{}`, including `catch {}` | 2, 5 |
| todo, fatal_error_message, unavailable_function, empty_xctest_method | placeholders | 5 |
| legacy_constructor, legacy_cggeometry_functions, legacy_random, legacy_hashing, legacy_multiple | `CGPointMake`, `arc4random`, `hashValue`, `% n == 0` | 1, 3 |
| first_where, last_where, contains_over_filter_count, contains_over_first_not_nil, sorted_first_last, empty_count, toggle_bool | hand-rolled stdlib methods | 1 |
| unneeded_synthesized_initializer | an init identical to the memberwise one | 6 |
| unused_optional_binding | `if let _ = x` | 4 |

## Judgment checks

1. `try?` with the result ignored, or `catch { print(error) }` and carry on. No SwiftLint rule targets it. https://realm.github.io/SwiftLint/rule-directory.html (no_empty_block, unhandled_throwing_task)
2. Method families where a default argument fits. "Default arguments are generally preferable to the use of method families." https://www.swift.org/documentation/api-design-guidelines/#parameter-names
3. One-caller free functions where a method or property fits. https://www.swift.org/documentation/api-design-guidelines/#general-conventions
4. Names that restate the type (`userArray: [User]`). "Omit needless words." https://www.swift.org/documentation/api-design-guidelines/#promote-clear-usage
5. Computed properties that do I/O or a linear scan without documenting it. https://www.swift.org/documentation/api-design-guidelines/#general-conventions

## Regex rules

Always: `step-comment`, `scaffold-name`, `coverage-ignore`, `placeholder-string`, `swift/try-optional-discard`, `swift/catch-print`, `swift/debug-print`.
Only when swiftlint did not check the file: `todo`, `swift/force-try`, `swift/force-cast`, `swift/empty-catch`, `swift/placeholder-fatal`, `swift/legacy-random`.
