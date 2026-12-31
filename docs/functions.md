# Function list

<div class="page-index" markdown>

**Index of this guide.** Each link opens another page. This page is in bold:

- Start: [Guide home](index.md), [Features](features.md), [Sources and formats](sources.md)
- Walkthroughs: [1. Electricity](electricity.md) (one table), [2. People](people.md) (many recordings), [3. Counter-Strike](counter-strike.md) (gameplay video)
- Look something up: [Options](options.md), [Settings files and commands](settings-files.md), [Gameplay checks](gameplay.md), [Add-ons](add-ons.md), [Everything else](more.md), [Error messages](problems.md), **Function list**

</div>

Most people don't need this page. It lists every function in the code, with its settings. A setting with `=` is optional, and shows what is used if you leave it out. `=...` means that value is too long to show. Most descriptions come straight from the code, so some are technical.

This page is made by `scripts/make_function_list.py`. For plain explanations, see [Features](features.md) and [Options](options.md).

## Steps of a job

These follow `input()`, joined by dots.

| Name | Settings | What the code says about it |
|---|---|---|
| `.analysis_mode()` | `mode=None` | Resolve the analyzer execution mode this pipeline runs under. |
| `.analyze()` | `name, parameters=None, mode=None, inputs=None, batch_size=None, analyzer=None, **options` | Run a registered stateful analyzer over this pipeline. Terminal. |
| `.apply()` | `name, **params` | Compatibility wrapper for string-based registered-operator dispatch. |
| `.as_angular()` | `field, max_rate=None` | Mark a column as an angle in degrees. |
| `.as_bitmask()` | `field, bits` | Mark a column as several on/off buttons in one number. |
| `.as_position()` | `field, dims=None, max_rate=None` | Join columns into one position. |
| `.at_rate()` | `hz` | Set how many rows there are per second. |
| `.bin()` | `metric, *args, bins=None` | Add a quantile-bin axis over a declared metric. |
| `.check()` | `policy=None, verify=False, **expectations` | Evaluate quality gates over the cheapest evidence this pipeline can produce. |
| `.collect()` | `n=None` | Count-path selection -> CurateResult. |
| `.curate()` | `method=None, n=None, hours=None, test_hours=None, weights=None, target=None, normalize=None, group_cap=None, **method_params` | Configure selection. Exactly one of n= (count path -> collect/output) or hours= (budget path -> output). Method defaults to uniform-bins when axes exist, ... |
| `.describe()` |  | The pipeline's resolved state — no data is touched. |
| `.enrich()` | `name, parameters=None, namespace=None, key=None, replace=False, mode=None, inputs=None, batch_size=None, analyzer=None, **options` | Run a registered analyzer and attach its result to a new pipeline. |
| `.expect()` | `**expectations` | Attach explicit quality gates evaluated by `preview()` and `review()`. |
| `.experiment()` | `arms, n, baseline=None` | Multi-arm comparison over THIS pipeline's sources. `arms` maps name -> Pipeline (its compiled strategy) or raw strategy dict. |
| `.explain()` | `inspect_sources=False` | Return a stable, structured execution plan without reading rows by default. |
| `.filter()` | `what, op=None, value=None, **kw` | `.filter("anomaly"/"dedup", **knobs)` adds a pre-pass filter; `.filter(metric, op, value)` adds a universal predicate (applies under every selection method). |
| `.group()` | `fn` | Set the source grouping key (group cap + split strata): fn(source_id) -> key. |
| `.head()` | `k=5` | First k Ticks of the first source (reads only what it needs). |
| `.join_video()` | `videos, column='frame', on='timestamp', tolerance=None, mismatch='error', provider=None` | Attach a lazily decoded video media column to every ordinary source. |
| `.measure()` | `name, spec=None, of=None, map=None, filter=None, scope=None` | Declare a per-segment metric. Forms: measure("hp") -> mean of the (auto-qualified) field measure("x_p95", "p95", of="x") -> reduce string + ... |
| `.options()` | `**kw` | Execution options: workers, executor ('local'\|'ray'), on_error, seed, streaming, resume, sample_hz, and progress callback or display mode. Unknown options ... |
| `.organize()` | `metric, *args, bins=None` | Compatibility alias for `bin`. |
| `.output()` | `path, preset=None, spec=None, container=None, shard_length=64, short_policy='keep', modalities=None, include=None, exclude=None, encoder=None, span_steps=None, span_seconds=None, categorical=None, preset_params=None, force=False, dry_run=False, inspect_sources=False` | Write shards + manifests + config.json. `.sample(hours=...)` routes through the hours-budget `write_dataset`; `.sample(n=...)` selects then writes each ... |
| `.preview()` | `max_sources=3, max_ticks_per_source=10000, examples=5` | Read a bounded source sample and summarize fields, missingness, and examples. |
| `.report()` | `**kw` | Feature pass only (no selection) -> dataset_report over the scored pool. |
| `.review()` | `n=None, path=None, examples=10, hist_bins=10, **output_options` | Review count selection, or write and review an hours-budget selection. |
| `.sample()` | `method=None, n=None, hours=None, test_hours=None, weights=None, target=None, normalize=None, group_cap=None, **method_params` | Configure selection; preferred alias for `curate`. |
| `.score()` | `name, out=None, **params` | Add a whole-pool SegmentScorer; its output feature is `out` (default: name). |
| `.semantic()` | `field, semantics, dims=None, bits=None, max_rate=None` | Refine inferred fields with a load-bearing core semantic. |
| `.split()` | `test=0.2` | Hold out a source-level test split: count path -> test_frac; hours path -> test share of the hours budget (unless test_hours was set explicitly). |
| `.stats()` | `**kwargs` | Summarize this pipeline at its current uncurated or count-selected stage. |
| `.tag()` | `*sources, min_frac=None` | Derive segment tags from categorical fields / 'stream.field' event sources; `min_frac` turns on tag-coverage at that floor fraction. |
| `.transform()` | `name, using=None, inputs=None, batch_size=None, device='cpu', **params` | Add a registered bounded transform that produces scalar segment features. |
| `.using()` | `registry` | Return a pipeline resolving extension names through an explicit overlay registry. |
| `.window()` | `window, stride=None, unit='steps'` | Set the segment window (and stride, default = window) in 'steps' or 'seconds'. |
| `.with_metadata()` | `namespace, key, value, replace=False` | Return a pipeline carrying caller-owned, namespaced JSON metadata. |

## Steps from add-ons

These work the same way. They come with Kuration but are built as add-ons. This table doesn't say which settings are optional.

| Name | Settings | What the code says about it |
|---|---|---|
| `.action_residual()` | `obs, action, k, out` | Action-conditioned k-nearest-neighbor predictive residual |
| `.action_state_consistency()` | `anomaly_type, baselines, calibration, controls, boundary, frames, actions, color_space, verify, metadata_key, replace` | Audit an already-written dataset for action-state consistency and attach the per-clip verdict to pipeline metadata (dataset mode only) |
| `.anomaly()` | `contamination, normalize` | Drop multivariate outliers with an Isolation Forest |
| `.balanced_selector()` | `feature, of, kind, bins, count` | Sample equally across quantile bins of a measured feature |
| `.cluster_balanced()` | `feature_space, clusters, feature_normalize, n, hours, test_hours, group_cap` | Joint k-means-cluster round-robin coverage over the feature space |
| `.collision()` | `map_for_source, map_registry, dist_path, disk_cache_dir, min_score, proximity, min_approach, max_residual, slide_angle, max_slide_speed, min_release_accel, max_release_vn` | Compose the CS2 collision-detection transform into a pipeline |
| `.collision_directional()` | `map_for_source, default_map, map_registry, ramp_models_path, fallback_ramp, disk_cache_dir, proximity, min_missing_speed, concentration_ratio, batch_size, inputs, metadata_key, replace` | Run directional collision detection over the tick stream and attach the verdict to pipeline metadata |
| `.dedup()` | `feature_space, threshold, n_clusters, normalize` | Feature-space SemDeDup near-duplicate removal |
| `.diverse_subset()` | `features, count, n_clusters, dedup_threshold` | Cluster-balanced selection over pre-measured features |
| `.dsir()` | `feature_space, clusters, feature_normalize, n, hours, test_hours, group_cap, dsir_bins, target` | Multivariate importance resampling over a quantized joint feature space |
| `.facility_location()` | `feature_space, clusters, feature_normalize, n, hours, test_hours, group_cap` | Submodular facility-location cluster ordering |
| `.k_center()` | `feature_space, clusters, feature_normalize, n, hours, test_hours, group_cap` | Farthest-point traversal of the cluster centroids |
| `.pixel_shift()` | `controls, boundary` | Measure pixel shift for every isolated key/mouse press |
| `.rare()` | `feature_space, clusters, feature_normalize, n, hours, test_hours, group_cap, knn_k, rare_sample` | Density-inverse kNN atypicality |
| `.rare_event_coverage()` | `of, feature, count, weight` | Weighted-sample toward windows containing a rare event |
| `.slam_motion_diversity()` | `axis, bins` | Add SLAM motion features and quantile-bin a selected diversity axis |
| `.slam_quality()` | `min_tracking_confidence, translation_ratio, translation_mad_multiplier, max_translation_step, max_turn_degrees, min_score` | Add SLAM reconstruction-quality signals and optionally filter windows |
| `.target_distribution()` | `target, n, hours, test_hours, group_cap` | Match the pool to an explicit target distribution |
| `.top_k()` | `weights, normalize, n, hours, test_hours, group_cap` | Rank by a weighted score and take the highest priorities |
| `.typical()` | `feature_space, clusters, feature_normalize, n, hours, test_hours, group_cap, knn_k, rare_sample` | Density kNN typicality |
| `.uniform_bins()` | `n, hours, test_hours, group_cap` | Round-robin declared bins for coverage-first selection |
| `.weighted()` | `weights, normalize, n, hours, test_hours, group_cap` | Sample without replacement, proportional to a weighted score |

## Everyday functions

Import these with `from kuration import ...`.

| Name | Settings | What the code says about it |
|---|---|---|
| `input` | `src=None, schema=None, adapter=None, sources=None, fields=None, time=None, entity=None, hz=None, kinds=None, sample=200, globals=None, registry=None, **adapter_kw` | Open a source as a `Pipeline`. Sniffs the source kind, infers the schema (unless `schema=` is given) from a sample, and builds the adapter — eagerly and loudly. |
| `read_text` | `path` | Read UTF-8-compatible text from a local path or fsspec URL. |
| `import_dataset` | `sources, out, adapter=None, schema=None, fields=None, time=None, entity=None, hz=None, kinds=None, adapter_options=None, source_id=None, split='train', shard_length=None, container='npz', force=False, registry=None` | Detect a registered adapter and import all of its data into Kuration. |
| `iter_shards` | `dataset, split=None, modalities=None, trim=True, container=None, with_meta=False, registry=None, verify=True` | Iterate a written dataset's shards as numpy arrays. |
| `inspect_dataset` | `dataset, verify=False, container=None, registry=None` | Summarize a curated artifact and optionally read every shard for integrity. |
| `compare_datasets` | `left, right, verify=False` | Compare two written datasets' schemas, output contracts, provenance, and sizes. |
| `record_stream` | `url, path, duration, transport='tcp', timeout=10.0` | Record `duration` seconds of a live RTSP stream's video to an MP4 file; return its path. |
| `SchemaSpec` | `name, fields, entity_axis=None, sample_hz=None, event_streams=..., globals=..., media=...` | The columns of a dataset and what each one means. |
| `Tick` | `time, entities, events=..., globals=..., media=...` | One timestep in the SDK's canonical record form — the interface between an `InputAdapter` (raw → canonical) and the generic buffer builder. An adapter's ... |
| `CuratedDatasetAdapter` | `dataset_dir, schema=None, registry=None` | Wrap one or more kuration dataset directories as a re-curatable source. |
| `HuggingFaceAdapter` | `schema, fields, dataset, split='train', config=None, time_column=None, entity_column=None, globals=None, source_column=None, load_kwargs=None` | Read a Hugging Face dataset by name. |
| `OutputSpec` | `modalities, shard_length, short_policy='keep', container='npz', presence_mask=True, vocabs=None` | Exactly what to save, and how. |
| `list_components` | `kind=None, registry=...` | Return JSON-safe descriptors for installed components without reading datasets. |
| `register_operator` | `name, fn=None, **metadata` | Register a compositional pipeline operator, directly or as a decorator. |
| `register_metric` | `name, **metadata` | Decorator: register a hand-written Python metric (the escape hatch for anything the closed grammar can't express). Duplicate names are a programmer error — ... |
| `register_scorer` | `name, factory, **metadata` | Register a whole-pool scorer factory under a unique name. |
| `register_batch_transform` | `name, factory=None, outputs=..., inputs=..., media_requirements=None, resources=None, lookbehind=0, lookahead=0, ownership=None, **metadata` | Register a transform factory, directly or as a decorator. |
| `register_method` | `name, fn, **metadata` | Register a selection-priority method in the default registry. |
| `register_filter` | `name, fn, **metadata` | Register a pre-pass filter callable and its component metadata. |
| `register_analyzer` | `name, factory=None, inputs=..., media_requirements=None, resources=None, lookbehind=0, lookahead=0, ownership=None, **metadata` | Register a discoverable analyzer factory, directly or as a decorator. |
| `register_adapter` | `name, factory, **metadata` | Register an input-adapter factory under a unique name. |
| `register_container` | `name, container=None, extension=None, writer=None, reader=None, **metadata` | Register a namespaced shard container without editing SDK dispatch code. |
| `register_encoder` | `name, factory, **metadata` | Register an output-encoder factory under a unique name. |
| `register_publish_hook` | `name, hook=None, fatal=True, **metadata` | Register `hook(event: DatasetPublished) -> None`, directly or as a decorator. |

## Advanced

Most people never need these. They are for building tools on top of Kuration. Many aren't functions you call: they are what Kuration hands back to you, or outlines for writing your own parts.

| Name | Settings | What the code says about it |
|---|---|---|
| `Analyzer` | `*args, **kwargs` | Minimum result contract for a user-owned stateful analyzer. |
| `apply_filters` | `segments, strategy, seed=0, workers=1` | Chain `strategy.filters` ([{type: anomaly\|dedup, ...knobs, feature_space?, per_group?}]) over the pool before binning/selection. A filter may carry its own ... |
| `apply_scorers` | `entries, segments, schema, adapter, seed=0, progress=None, registry=None, on_error='raise', errors=None` | Run each scorer over the whole pool and write its output into `seg.features[output]`. Buffers are materialized once and shared across buffer-needing ... |
| `apply_transforms` | `calls, segments, adapter, registry, progress=None, on_error='raise', errors=None` | Populate transform outputs while bounding raw-window memory. |
| `apply_transforms_to_windows` | `calls, segments, windows, adapter, registry, contexts=None, progress=None` | Apply transforms to already-bounded windows without rereading or caching a source. |
| `Arm` | `name, strategy, transforms=..., registry=None` | One of the ways of choosing in a comparison: a name and its strategy. |
| `ARTIFACT_FORMAT_VERSION` |  | The version number of the saved-dataset format. |
| `assign_splits` | `source_groups, test_frac, seed` | Partition sources into 'train'/'test', stratified by `group` at `test_frac`. |
| `BatchTransform` | `*args, **kwargs` | What an add-on must have to measure many windows together, such as with an AI model. |
| `bin_segments` | `segments, axes` | Assign each segment an N-tuple `bin` over the axes (empty axes -> bin = ()). |
| `build_config` | `schema, strategy, results, seed, started=None, ended=None` | Build the reproducibility configuration embedded in a curated dataset. |
| `build_window` | `schema, ticks` | Build a `WindowBuffer` from a window of canonical `Tick`s — generic, schema-driven, domain-free. The entity roster is the union of entity ids seen in the ... |
| `canonical_hash` | `value` | Return a deterministic SHA-256 hash of one JSON-compatible value. |
| `check_plugins` | `target=None` | Validate installed plugin entry points, or one entry-point name/importable module. |
| `check_quality` | `report, expectations=None, **kwargs` | Evaluate expectations and raise `QualityGateError` when any check fails. |
| `checkpoint_feature_stage` | `schema, adapter, sources, define, registered, segmenter, checkpoint, batch_size=1024, tags_spec=None, predicates=..., transforms=..., registry=None, group_of=None, tags_of=None, on_error='skip', progress=None, max_in_flight=2, memory_budget=None, retain_predicate_failures=False` | Run a fused feature island with bounded batches and producer backpressure. |
| `CheckpointIdentity` | `logical_plan_hash, physical_plan_hash, input_fingerprints=..., schema=..., components=..., parameters=...` | A fingerprint of a job. Kuration uses it to make sure it only continues the same job. |
| `cli_progress` | `file=None` | Return a throttled stderr renderer for structured progress events. |
| `compile_metric` | `spec, schema` | Compile a metric spec to `fn(WindowBuffer) -> float` against `schema`. Raises ValueError on any unknown token (loud failure — no silent fallbacks). |
| `compile_physical_plan` | `pipeline, memory_budget=None, spill_path=None` | Fuse compatible operators and isolate global/materializing barriers. |
| `ComponentDescriptor` | `name, kind, description='', parameters=..., capabilities=..., execution_traits=None, extra=None, install_hint=None, package=None, version=None, schema_version=1, documentation=None, stability='stable', module=None, fingerprint=None` | The details of one built-in part or add-on, such as its name, description, settings and version. |
| `Container` | `extension, writer, reader` | Third-party container contract: extension plus write/read callables. |
| `curate` | `schema, adapter, sources, strategy, segmenter, target_size, seed=0, group_of=None, tags_of=None, test_frac=0.0, workers=1, on_error='skip', streaming=False, progress=None, transforms=..., registry=None, executor='local'` | Curate a target-count segment set from `sources`. |
| `CurateResult` | `selected, all_segments, schema, strategy, splits=..., errors=..., source_tracks=..., execution=None, seed=0` | What `.collect()` gives you: the windows it chose, all the windows it measured, and any recordings it skipped. |
| `dataset_report` | `segments, metrics=None, hist_bins=10` | Distribution summary over `segments`. `metrics` defaults to every feature present. |
| `DatasetAnalyzer` | `*args, **kwargs` | Optional contract for analyzers that can be driven by `kur-check`. |
| `DatasetComparison` |  | Structured differences between two curated dataset artifacts. |
| `DatasetInspection` |  | Metadata and optional integrity results for one written dataset artifact. |
| `DatasetPreview` |  | Bounded source sample describing inferred fields, quality, and examples. |
| `DatasetPublished` | `out_dir, result, manifest, params, context, job=None` | What a publish hook receives (treat every field as read-only). |
| `DatasetReport` |  | What `.report()` gives you: a summary of each measurement, with nothing chosen. |
| `DatasetWriteResult` |  | What `.output()` gives you: what was saved and how much. |
| `default_registry` |  | The list where Kuration keeps its built-in parts and your add-ons. |
| `describe_component` | `kind, name, registry=...` | Return one installed component descriptor as a JSON-safe dictionary. |
| `detect_adapter` | `source_uri, registry=None` | Return the uniquely highest-confidence registered adapter for a source. |
| `dump_segment_manifest` | `path, segments` | Write scored segments and the artifact format version as JSON. |
| `empty_like` | `schema, T, E` | Allocate a zero/NaN buffer matching `schema` — a convenience for adapters/tests that then fill cells in. Numeric fields are NaN, codes -1, nothing valid yet. |
| `evaluate_quality` | `report, expectations=None, **kwargs` | Evaluate a closed quality policy without raising, returning every check result. |
| `ExecutionBackend` | `*args, **kwargs` | What a tool for running work must be able to do. The built-in choices are this computer and Ray. |
| `ExecutionPlan` | `source, schema, window, strategy, output, options, stages=..., warnings=..., physical_plan=None` | What `.explain()` gives you: what the job will do, with warnings. |
| `exists` | `path` | Return whether a local path or fsspec URL exists. |
| `ExperimentResult` |  | What `.experiment()` gives you: how each way of choosing compares. |
| `external_quantile_edges` | `partitions, feature, n_bins, spill_dir=None` | Compute NumPy-compatible exact quantile edges from pinned partition generations. |
| `external_top_k` | `partitions, weights, target_size, normalize='quantile', spill_dir=None, predicates=...` | Exact stable top-k using a disk-backed feature index. |
| `external_uniform_bins` | `partitions, axes, target_size, seed=0, spill_dir=None, predicates=...` | Select exact uniform bins while holding immutable partition snapshots. |
| `external_weighted` | `partitions, weights, target_size, normalize='quantile', seed=0, spill_dir=None` | Select the highest exact Gumbel priorities with a fixed-size heap. |
| `FeatureEngine` | `schema, define=None, registered=None, tags_spec=None, registry=None` | Compile metrics and optional tag rules, then populate `Segment` objects. |
| `FeatureStageResult` | `commits, errors, source_tracks, telemetry=...` | What the measuring step reports when it saves its results to disk piece by piece, instead of holding them all in memory. |
| `FieldSpec` | `name, kind, dims=..., semantics=None, bits=..., max_rate=None` | One column in a schema: its name, whether it holds a number, several numbers or text, and any special meaning, such as a position. |
| `fill_to_hours` | `items, train_hours, test_hours, max_group_overshoot=None, tag_coverage=None, seed=0, return_stats=False` | Admit items (each {id, source_id, priority, seconds, group, tags?}) to the train/test hour budgets in descending priority. Sources are pre-partitioned into ... |
| `FrameRef` | `uri, source_id, frame_index, timestamp, stream_index=0, pts=None, time_base=None` | Points to one video frame: which file, which frame and what time. It doesn't hold the picture itself. |
| `get_adapter` | `name, registry=None, **kwargs` | Construct a named adapter, loading plugins on demand. |
| `get_analyzer` | `name, registry=None, **params` | Construct a named analyzer after validating its descriptor parameters. |
| `get_encoder` | `name, registry=None, **kwargs` | Construct a named output encoder, loading plugins on demand. |
| `get_execution_backend` | `name` | Construct the named `local` or `ray` execution backend. |
| `get_scorer` | `name, registry=None, **kwargs` | Construct a named scorer, loading plugins on demand. |
| `get_transform` | `name, registry=None` | Return a registered transform factory, loading plugins before failing loudly. |
| `HDF5Adapter` | `schema, fields, globals=None` | Map datasets in one HDF5 file to a canonical single-entity tick stream. |
| `hours_selection_review` | `result` | Explain an hours-path `DatasetWriteResult` without another scoring pass. |
| `HoursSelectionReview` |  | Hours-budget admission, rejection, utilization, split, and priority review. |
| `IDENTITY_COLUMNS` |  | The names of the columns that say which window a row describes, such as its recording, start and end. |
| `infer_schema` | `sample, name='inferred', time=None, entity=None, hz=None, kinds=None` | Infer `(SchemaSpec, hints)` from a sample: list[dict] rows, dict-of-arrays, or list[Tick]. `hints["fields"]` is exactly the `fields=` mapping ... |
| `InputAdapter` | `*args, **kwargs` | What a file reader must have: a schema, and a `ticks()` function that hands over one moment at a time. |
| `iter_external_hash_dedup` | `partitions, feature_names=None, per_group=False, spill_dir=None` | Yield canonical exact-vector first occurrences from pinned partitions. |
| `iter_external_span_items` | `prioritized_segments, source_tracks, sample_hz, span_len=None, clip_aggregate='max', group_of=None, spill_dir=None` | Aggregate a prioritized segment stream into bounded per-span fill items. |
| `iter_external_top_k_priorities` | `partitions, weights, normalize='quantile', spill_dir=None` | Yield every segment and its exact normalized top-k priority in canonical order. |
| `iter_external_uniform_priorities` | `partitions, axes, seed=0, spill_dir=None` | Yield exact uniform-bin priorities from pinned partition generations. |
| `iter_external_weighted_priorities` | `partitions, weights, normalize='quantile', seed=0, spill_dir=None` | Yield exact reference-compatible Gumbel weighted priorities canonically. |
| `iter_segment_batches` | `segments, batch_size, **kwargs` | Convert an iterable without retaining more than `batch_size` Python segments. |
| `JOB_SCHEMA_VERSION` |  | The version number of the settings-file format. |
| `JoinedMediaAdapter` | `adapter, videos, provider=None, column='frame', on='timestamp', tolerance=None, mismatch='error'` | Align one video with every source from an existing adapter. |
| `JsonlAdapter` | `schema, fields, time_column=None, entity_column=None, globals=None` | Reads JSON Lines files. |
| `load_plugins` | `modules=..., include_entry_points=True` | Load explicit registration modules and installed `kuration.plugins` entry points. |
| `load_strategy` | `name_or_spec, schema, registry=None, available_metrics=...` | Load a strategy from a dict or JSON file path. Validates `define` (compiles each DSL metric against `schema`) and that every referenced metric is either ... |
| `loaded_plugin_modules` |  | Return loaded plugin module names in deterministic sorted order. |
| `local_copy` | `path` | Yield a real local path for reading; a remote object is downloaded to a tempfile. |
| `LocalExecutionBackend` |  | In-process ordered execution backend. |
| `MediaProvider` | `*args, **kwargs` | What a video reader must be able to do. For replacing the built-in one. |
| `MediaSpec` | `name, kind, dtype, shape, layout='HWC', color_space='RGB', timing='pts', capabilities=...` | Semantic description of an auxiliary media column. |
| `method_priorities` | `segments, strategy, seed=0, workers=1` | Return one selection priority per segment for a feature-space strategy. |
| `migrate` | `value, out=None` | Migrate a job/config dict or JSON path, optionally writing the result. |
| `migrate_config` | `config` | Return a deep-copied config updated to the current artifact version. |
| `migrate_job` | `job` | Return a deep-copied job updated to the current job-schema version. |
| `Modality` | `name, dtype, shape, src_kind, src_arg` | One thing to save: its name, number type, shape and where it comes from. |
| `notebook_progress` |  | Return a compact, multi-phase progress renderer for Jupyter frontends. |
| `NpzAdapter` | `schema, fields, globals=None` | Map arrays in one NumPy NPZ archive to a canonical single-entity tick stream. |
| `OperatorResources` | `cpu=1.0, gpu=0.0, memory_bytes=None, preferred_batch_size=None, max_batch_size=None` | Portable resource and batch bounds for one logical operator. |
| `OperatorTraits` | `scope, shape, fusible, passes='one', state_bound='constant', required_columns=..., produced_columns=..., resources=..., determinism='stable-key', checkpoint='partition-reusable'` | Machine-readable execution requirements for a logical operator. |
| `output_preset` | `name, schema, registry=..., **params` | Resolve a registered output preset into a validated `OutputSpec`. |
| `OutputEncoder` |  | What an add-on must have to make new values for the saved files. |
| `ParquetDatasetAdapter` | `schema, fields, path, source_per='part', time_column=None, entity_column=None, globals=None` | Reads a folder of Parquet files. |
| `PartitionCommit` | `partition_id, identity, data_file, rows, sha256, columns, size_bytes=0, key_range=None, reducer_state=None, errors=...` | A record that one piece of saved progress was finished, with a checksum to detect damage. |
| `PassthroughEncoder` |  | No `encoder:` modalities — every modality is field:/segment:. The default. |
| `PhysicalOperator` | `id, name, traits, parameters=..., component=None` | One step in the detailed plan of how a job will run. |
| `PhysicalPlan` | `version, backend, stages, memory_budget=None, spill_path=None, warnings=...` | Backend-neutral, deterministic physical plan. |
| `PhysicalStage` | `id, mode, operators, passes, materializes_input, checkpoint, barrier_reason=None, estimated_peak_memory=None, resources=...` | A group of steps in that plan that run together. |
| `Pipeline` | `schema, adapter, sources, in_memory, ops, registry=None` | Immutable curation pipeline. Build via `kuration.core.pipeline.input(...)`; every operator returns a new Pipeline. |
| `plugin_failures` |  | Return persistent diagnostics for ambient entry points that failed discovery. |
| `plugin_provenance` | `registry=None` | Host-independent plugin fingerprints plus ambient discovery failure records. |
| `PluginCheckResult` | `name, value, descriptors=..., errors=..., warnings=...` | One independently loaded plugin's descriptor and discovery diagnostics. |
| `preview_dataset` | `schema, adapter, sources, max_sources=3, max_ticks_per_source=10000, examples=5` | Read a bounded source sample and summarize shape, quality, and representative ticks. |
| `progress_callback` | `progress='auto'` | Resolve a progress selection into the SDK's structured callback contract. |
| `ProgressCallback` | `*args, **kwargs` | A function of yours that Kuration calls with progress updates, or `None` for no updates. |
| `ProgressSpec` | `*args, **kwargs` | What you can give as `progress=`: your own function, a display style such as `"auto"`, or `True` or `False`. |
| `PublishHookError` | `message, failures` | One or more fatal publish hooks failed *after* the dataset was committed. |
| `PyAVMediaProvider` | `remote_cache_size=4` | CPU RGB provider backed by PyAV, with bounded reuse of staged remote videos. |
| `QualityGateError` | `result` | Raised when one or more configured quality expectations fail. |
| `QualityGateResult` |  | Pass/fail results for explicit dataset quality expectations. |
| `quantile_bins` | `values, n_bins` | n_bins-1 edge values defining n_bins equal-frequency bins. |
| `RayExecutionBackend` | `**init_kwargs` | Optional Ray task backend with input-ordered result assembly. |
| `read_shard_arrays` | `entry, container, modalities=None, trim=True, registry=None, verify=True` | Load one manifest entry's shard into `{modality -> (T, *shape)}`. Reshapes tensor modalities to their declared rank (restores Parquet-flattened columns) ... |
| `register_compiled` | `name, fn` | Register a DSL-compiled metric. Overwrites on re-registration: a strategy's `define` block recompiles to an equivalent fn and workers re-register per run, ... |
| `register_preset` | `name, factory, **metadata` | Register an output-preset factory in the default registry. |
| `register_transform` | `name, factory=None, outputs=..., inputs=..., media_requirements=None, resources=None, lookbehind=0, lookahead=0, ownership=None, **metadata` | Register a transform factory, directly or as a decorator. |
| `Registry` | `parent=None` | A deterministic component registry. Child entries shadow a parent without mutation. |
| `render_html_report` | `*reports, title='kuration review'` | Render one or more typed/mapping reports as a self-contained static HTML document. |
| `ResourceSpec` | `num_cpus=1.0, num_gpus=0.0, memory=None` | How many processors, how many graphics cards and how much memory to ask Ray for, for each piece of work. It has no effect when the work runs on this computer without Ray. |
| `run_dataset_analyzer` | `name, dataset, parameters=None, options=None, registry=None` | Construct and run a CLI-compatible analyzer against a written dataset. |
| `run_experiment` | `schema, adapter, sources, arms, segmenter, target_size, seed=0, baseline=None, group_of=None, tags_of=None, workers=1, on_error='skip', streaming=False, progress=None, executor='local'` | Score a shared source pool once and compare selections from multiple strategy arms. |
| `run_stream_analyzer` | `name, schema, adapter, sources, segmenter, parameters=None, options=None, inputs=None, batch_size=None, device='cpu', on_error='raise', progress=None, registry=None, analyzer=None` | Drive a stream-capable analyzer over a segmented tick stream in one bounded pass. |
| `schema_from_output` | `output_spec, name='curated', sample_hz=None, entity_axis='e'` | Derive a SchemaSpec whose fields are the dataset's scalar/1-D-vector modalities. |
| `score_sources` | `schema, adapter, sources, define, registered, segmenter, tags_spec=None, group_of=None, tags_of=None, workers=1, on_error='skip', streaming=False, progress=None, executor='local', registry=None, required_fields=...` | Return (all_segments_sorted, errors, source_tracks). |
| `Segment` | `source_id, start_idx, end_idx, time_range, features=..., records=..., bin=..., tags=..., group=None` | One window: which recording it came from, where it starts and ends, its measurements and its labels. |
| `segment_priorities` | `segments, strategy, seed=0, workers=1` | Per-segment priority (higher = admit sooner), aligned with `segments`. Consumed by the hours-budget fill and by the set-based `select` below. ... |
| `SegmentBatch` | `record_batch` | A bounded, immutable Arrow `RecordBatch` of segment metadata and features. |
| `Segmenter` | `window, stride, unit='steps', sample_hz=None` | Create fixed-width, fixed-stride windows in steps or seconds. |
| `SegmentScorer` | `*args, **kwargs` | What an add-on must have to score all the windows at once. |
| `select` | `segments, strategy, target_size, tag_vocab=..., seed=0, workers=1` | Run the strategy's method, then its enabled post-passes (tag coverage, group cap). Callers pre-sort `segments` by (source_id, start_idx) so seeded RNGs are ... |
| `selection_review` | `result, seed=0, examples=10, hist_bins=10` | Compare a `CurateResult` candidate pool with its selected segments. |
| `SelectionReview` |  | Candidate-versus-selected distribution, coverage, rationale, and examples. |
| `shard_entries` | `dataset, split=None, container=None` | Return (manifest entries, container), optionally filtered to one split. Shard paths are always resolved against the dataset directory for artifact ... |
| `SplitLeakageAnalyzer` | `check_groups=True` | Audit source and optional group assignments across dataset splits. |
| `StageCheckpoint` | `root, stage_id, identity` | Checkpoint namespace for one physical stage and one execution identity. |
| `stats` | `subject, hist_bins=10, max_sources=3, max_ticks_per_source=10000, examples=5, max_values=100000, content=True, verify=False, progress=None, registry=None` | Return extensible lifecycle statistics for a pipeline, selection, or artifact. |
| `StatsExamples` |  | Bounded examples selected from a stats report for human review. |
| `StatsReport` |  | Unified statistics over an input pipeline, selection, or written artifact. |
| `Strategy` | `name, define, axes, method, weights, normalize, target, tag_coverage, group_cap, resolved, predicates=None, feature_space=None, method_params=None, filters=None, tags=None, scorers=None, registry=None` | The full set of choices for a job: what to measure, what limits to apply and how to choose. |
| `StreamAnalyzer` | `*args, **kwargs` | Optional contract for analyzers that can be driven over a raw tick stream. |
| `TimeseriesAdapter` | `schema, fields, time_column=None, entity_column=None, globals=None` | Configured by a column mapping over a `SchemaSpec`. |
| `Track` | `source_id, entity_id, records, meta=...` | The readings for one person or object, in time order. It covers a whole recording, or only the part being saved. |
| `tracks_from_ticks` | `schema, ticks, source_id` | One Track per entity seen in the source (full-source span). Globals are merged into every record so they're addressable as `field:` modalities. |
| `TransformContext` | `device, schema, transform, seed=None, ownership=None, lookbehind=..., lookahead=..., owned_lengths=None, inputs=..., valid_steps=None` | Typed metadata and boundary context for one transform batch. |
| `union_define` | `arms` | Merge every arm's `define` specs. A shared metric name must mean one thing — conflicting specs for the same name raise (the score-once contract depends on it). |
| `validate_expectations` | `expectations` | Validate and copy the closed quality-policy grammar. |
| `ValidationResult` |  | The result of checking a settings file. |
| `VideoAdapter` | `sources, provider=None, column='frame', rate_tolerance=1e-09` | One video source becomes ticks containing a lazy `media:frame` reference. |
| `VideoMetadata` | `uri, width, height, frame_count, duration, average_rate, stream_index=0, variable_rate=False, codec=None` | Facts about a video, such as its width, height, length and frame rate. |
| `WindowBuffer` | `schema, T, E, numeric, codes, vocabs, valid, events=..., globals=...` | The data inside one window. This is what your own measurement function receives. |
| `write_bytes` | `path, data` | Publish bytes with atomic local replacement or a complete staged remote object. |
| `write_config` | `path, config` | Serialize a configuration dictionary as indented JSON to a local or remote path. |
| `write_dataset` | `out_dir, schema, adapter, sources, strategy, segmenter, spec, encoder=None, train_hours, test_hours=0.0, sample_hz=None, seed=0, group_of=None, tags_of=None, clip_aggregate='max', span_steps=None, span_seconds=None, workers=1, on_error='skip', resume=False, force=False, streaming=False, progress=None, transforms=..., registry=None, executor='local', memory_budget=None, batch_size=1024, checkpoint_dir=None, spill_dir=None, approximation='exact', max_in_flight=2, context=None, on_hook_error=None, job_spec=None` | Write the best spans for an hours budget as one committed dataset artifact. |
| `write_html_report` | `path, *reports, title='kuration review'` | Write a self-contained review HTML document and return `path` as a string. |
| `write_text` | `path, text` | Publish UTF-8 text with atomic local replacement or a complete staged remote object. |
| `write_track` | `out_dir, track, spec, encoder=None, schema=None, split='all', resume=False, name_suffix='', media_provider=None, resume_entries=None, registry=None` | Write all shards for one track and return manifest entries. |
| `ZarrAdapter` | `schema, fields, globals=None` | Map arrays in one local or remote Zarr store to a canonical tick stream. |
