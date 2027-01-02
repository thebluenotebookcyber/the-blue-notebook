# Day 12 – Configuration Validation and Reliability

## Objective

Strengthen RDRS startup reliability by validating the application's YAML configuration before the rest of the monitoring pipeline uses it.

The goal of this milestone was to detect missing sections, incorrect data types, invalid values and inconsistent thresholds early, with clear errors rather than allowing malformed settings to cause unpredictable behaviour later.

## Work completed

1. Added strict configuration validation to `app/core/config.py`.
2. Added a reusable finite-number validator that rejects booleans, NaN and infinity.
3. Validated required configuration sections and application settings.
4. Validated monitoring paths, entropy settings, detection windows and correlation windows.
5. Added consistency checks for CPU and file-activity risk-scoring rules.
6. Validated severity thresholds and the combined maximum risk score.
7. Added validation for optional alert-persistence settings.
8. Created `tests/test_config.py` with valid, invalid, boundary and loading scenarios.
9. Ran the complete regression suite and confirmed the configured application could load successfully.

## Implementation details

### 1. Configuration loading and validation order

The `load_config()` function performs these steps:

1. Checks that the configured YAML file exists.
2. Opens the file using UTF-8 encoding.
3. Parses it with `yaml.safe_load()`.
4. Rejects an empty file or a root value that is not a dictionary.
5. Calls `_validate_config()`.
6. Returns the configuration only after validation succeeds.

This ensures callers receive validated settings rather than an unchecked YAML object.

A missing file raises `FileNotFoundError`. Invalid YAML syntax is allowed to raise the YAML parser's `yaml.YAMLError`. An empty or structurally invalid root raises `ValueError`.

### 2. Required sections and application settings

The validator requires these top-level sections to be dictionaries:

- `app`
- `monitoring`
- `entropy`
- `detection`
- `correlation`
- `risk_scoring`

It then checks that the application name is a non-empty string and `simulation_mode` is a Boolean.

Monitoring requires `watch_paths` to be a non-empty list containing only non-empty strings.

### 3. Defensive numeric validation

The helper `_is_valid_number()` accepts integers and floating-point values, but rejects Boolean values and non-finite numbers.

This matters in Python because `bool` is a subclass of `int`. A simple integer or numeric type check can therefore accidentally accept `True` or `False` as numeric configuration.

The helper also uses `math.isfinite()` to reject NaN and positive or negative infinity. These values can undermine comparisons and threshold logic.

### 4. Entropy, detection and correlation settings

The validator checks:

| Setting | Validation |
|---|---|
| `entropy.sample_size` | Positive integer; Boolean is rejected |
| `entropy.high_entropy_threshold` | Finite number from 0 through 8 |
| `detection.time_window_seconds` | Positive finite number |
| `detection.modified_files_threshold` | Positive integer; Boolean is rejected |
| `correlation.time_window_seconds` | Positive finite number |

The entropy threshold range reflects the theoretical range of Shannon entropy for byte values, from 0 to 8 bits per byte.

### 5. Risk-scoring consistency

Both the `cpu` and `file_activity` risk-scoring sections must define moderate, high and critical thresholds and their corresponding points.

For each section, the validator enforces:

- Thresholds must be finite and non-negative.
- Thresholds must strictly increase from moderate to high to critical.
- CPU thresholds must not exceed 100.
- Risk points must be non-negative integers; Booleans are rejected.
- Risk points must not decrease as the severity of the signal increases.

The validator calculates the maximum possible CPU points plus the maximum possible file-activity points. Their combined maximum must not exceed 100.

These checks protect the assumptions used by the rule-based risk-scoring configuration. They do not change the scoring algorithm itself.

### 6. Severity thresholds

The severity configuration requires `low_minimum`, `medium_minimum` and `high_minimum`.

Each value must be a finite number from 0 through 100, and the three values must be strictly increasing.

This validates the configured boundaries. It does not add a new severity category or alter the existing severity-mapping implementation.

### 7. Optional alert persistence settings

The `alert_persistence` section is optional.

If present, it must be a dictionary. Its `enabled` setting must be Boolean. When persistence is enabled, `database_path` must be a non-empty string.

When persistence is disabled, a database path is not required by this validator.

### 8. Automated test coverage

The new `tests/test_config.py` covers:

- Successful loading of the real application configuration.
- Missing configuration files.
- Empty YAML files.
- Invalid YAML syntax.
- YAML roots that are lists rather than dictionaries.
- A valid configuration accepted by the validator.
- Missing required sections.
- Invalid application, monitoring, entropy, detection, correlation and persistence values.
- Incorrectly ordered CPU and file-activity thresholds.
- CPU thresholds above 100.
- Negative and Boolean risk points.
- Combined maximum risk scores above 100.
- Invalid severity threshold ordering and values.
- Missing risk-scoring subsections.
- Enabled persistence without a database path.
- Disabled persistence without a database path.

The tests use a fixture containing a valid configuration and `deepcopy()` to isolate mutations between test cases. Parameterised tests exercise multiple invalid inputs through the same validation behaviour.

## Verification results

The Day 12 implementation was verified with:

```powershell
python -m pytest -q
```

**Result: 135 tests passed.**

The actual application configuration was also loaded through the public loader:

```powershell
python -c "from app.core.config import load_config; load_config(); print('Configuration validation successful')"
```

**Result:** `Configuration validation successful`.

These checks demonstrate that the current project configuration passes the new validation rules and that the full regression suite remains green.

## Security and reliability value

Configuration is part of an application's trusted operating environment. Incorrect thresholds, missing paths or unexpected types can cause monitoring and scoring components to behave incorrectly.

Failing early with explicit validation errors makes configuration problems easier to identify and reduces the chance of running the application with malformed settings.

This is a reliability and defensive-programming improvement. It does not itself detect ransomware, establish process-to-file attribution or guarantee that every configuration is operationally appropriate.

## Limitations and future improvements

The current validator checks the expected structure and constraints implemented in code. Potential future improvements include:

- More explicit validation of path existence and directory permissions.
- Validation of duplicate monitoring paths.
- A formal schema-based configuration definition.
- More granular error reporting that identifies every invalid field in one pass.
- Tests for additional YAML scalar and nested-structure edge cases.
- Configuration versioning and migration support.

These are potential enhancements, not capabilities claimed as complete in this milestone.

## Outcome

**Day 12 completed:** RDRS now validates its configuration during loading, rejects invalid structures and values, checks risk-scoring and severity consistency, and verifies optional alert-persistence settings. The new configuration test module was added, the full test suite passed 135 tests, and the real application configuration loaded successfully.

## Daily reflection

This milestone reinforced that configuration is not just a collection of values. It is input to the application's behaviour and should be treated with the same care as other external input.

A particularly important Python detail was the relationship between Booleans and integers. Rejecting Boolean values explicitly prevents values such as `True` from silently passing numeric checks. Rejecting NaN and infinity also makes threshold comparisons more predictable.

## Next milestone

Continue the documentation backfill by consolidating the system's architecture and implemented feature behaviour into technical documentation, then update the project README so it reflects the current implementation rather than the early prototype.

---

**The Blue Notebook** – Learn → Understand → Practice → Document → Share.
