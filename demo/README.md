# Replaying concurrent-ruby #1062 against jp_prefecture

Open the [one-page handout](maintainer-demo.pdf) for the walkthrough. The full downstream suite passed 74 examples on the producer base, failed to load seven spec files twice on the head, and passed all 74 on the head with the downstream logger fix.

The [owner demo PR](https://github.com/commitkin/demo-concurrent-ruby/pull/1) replays the exact 11-file upstream patch. Its head is `42f90bd6bfc5af9db51697e9fb14abe51d70e26c`. Using full Git blob IDs, the SHA-256 of both binary diffs is `84c773599a81611a15ccfb34017cf35acd0565765aa3ca138d86e0f08555530c`. The [consumer workflow](https://github.com/commitkin/demo-jp-prefecture/blob/a515c604f1bb4a5dc98bf3a315a9ea3e9850063d/.github/workflows/commitkin-compatibility.yml) pins the fixed native runner. The [GitHub checks API for this head](https://api.github.com/repos/commitkin/demo-concurrent-ruby/commits/42f90bd6bfc5af9db51697e9fb14abe51d70e26c/check-runs) returned zero runs when the handout was prepared. The recorded regression below is from local Docker.

## Rerun the native comparison

Check out [Commitkin runner commit 886ebbb](https://github.com/commitkin/commitkin/commit/886ebbb5db56ed00b958a4e56073859cc0b75588). With its Go toolchain, Python and Docker available, run this from the extracted demo directory.

```sh
python3 rerun-native.py /path/to/commitkin
```

The command invokes the native comparison engine, including its own retry, then compares both producer revisions again against the logger-fixed downstream. It verifies the archived inputs before building. The [native execution log](observed/native-fixed.log) contains the full RSpec output, both verdicts and the package fingerprints returned by the engine. The [public control revision](https://github.com/commitkin/demo-jp-prefecture/commit/3699b54798da14b941db2a3bb8d10afefd808f6f) applies the downstream maintainer’s exact one-line patch. The [test driver](observed/native-fixed.go.txt) uses a Go overlay to run against the selected checkout.

## Rerun the original Ruby adapter comparison

Extract the archive into a writable folder. With Python 3.8+ and Docker running in Linux container mode, run this command from the extracted `demo` directory on macOS or Linux. The pinned platform is Linux x86-64. Apple silicon uses Docker's amd64 emulation.

```sh
python3 rerun.py
```

Docker needs access to Docker Hub for the initial Ruby base image unless that digest is already cached. All four Git archives, the Ruby test adapter and the dependency gems are included. Image build steps and test containers run without network access. The command prints each result and exits zero only for the verified four-run pattern. Full output goes to a fresh `replay-results-*` folder beside the script. The original recording is in `observed/`.

## Talk track · about 30 seconds

“Here’s a small change in concurrent-ruby that stopped loading Ruby’s logger. This project, jp_prefecture, uses Active Record to turn Japanese prefecture codes into names. On the parent commit, all 74 of its examples pass. Switch just the gem to the PR head and seven spec files can’t even load. Run it again and the same seven fail. Keep that gem and add the maintainer’s one-line logger fix, and all 74 pass again. The fixed Commitkin runner classified that as a new regression and the logger-fixed comparison passed.”

## What actually ran

On December 10, 2026, the local replay built the actual PR base and head with Commitkin’s Ruby adapter, then installed each built gem into a fresh, isolated directory and ran the downstream project’s original command, `bundle exec rspec`. The test files, library files, CI appraisal and gemspec came from the unmodified downstream Git snapshots. The control uses the fix PR head, whose entire diff adds `require 'logger'` on the line before `require 'active_record'`. [Downstream diff](https://github.com/chocoby/jp_prefecture/pull/72/files)

The configuration was CRuby 3.2.5, Bundler 2.4.19, Active Record / Active Model / Active Support 7.0.8.7 and SQLite gem 1.7.3 on Debian Bookworm, linux/amd64. The suite used its in-memory SQLite database, with `CI=true` and `RAILS_ENV=test`. The upstream CI selects `gemfiles/rails70.gemfile`. The adapter expects a root Gemfile, so the harness stages a root loader that evaluates that exact appraisal and a single lockfile shared by all attempts. The downstream project did not commit a historical CI lockfile. This is one reconstructed affected configuration. The maintainer also reported Rails 6.0 and 6.1. [CI matrix](https://github.com/chocoby/jp_prefecture/blob/ae5825932bd0ec73dd98d389bf7b4b7cf9197cc7/.github/workflows/build.yml) · [Appraisal](https://github.com/chocoby/jp_prefecture/blob/ae5825932bd0ec73dd98d389bf7b4b7cf9197cc7/gemfiles/rails70.gemfile) · [Incident report](https://github.com/chocoby/jp_prefecture/pull/72)

**Native result.** The [runner fix](https://github.com/commitkin/commitkin/pull/32) lets the Go engine retry this failure. On the affected downstream it returned `regression / candidate_failed`. Both head attempts identified the same seven spec files and the same missing constant. On the fixed downstream it returned `pass`. The original parser's `unrecognized_output` is preserved in [the earlier log](observed/native-runner.log).

**Official GitHub check.** The production Commitkin App (ID 2043789, slug `commitkin`) has a selected-repository installation on the Commitkin organization. Both demo repositories need access. The fixed runner digest is `fff37746cbbbe86f85a6caa58499daed44b7509e4028b9d0d69591384cf9d093`; the production release endpoint returned HTTP 404 for it. A rebuild of the parent runner matched the digest served by the production workflow. Building the test image from the anonymous GitHub download of the demo consumer produced the same Docker image ID as the native test. The owner can [select the two demo repositories](https://github.com/organizations/commitkin/settings/installations/95231858) and authorize merging and deploying [the runner fix](https://github.com/commitkin/commitkin/pull/32). After release, use the production workflow's published digest, [register the Ruby gem](https://app.commitkin.com/gems/new) as `concurrent-ruby` with manifest `concurrent-ruby.gemspec`, then verify `bundle exec rspec` on the consumer's root `Gemfile.lock`. Once verification passes, update the open demo PR description with the verified consumer revision. Its pull-request webhook schedules a fresh comparison on the same head.

## Source and package identity

| Input | Exact revision |
| --- | --- |
| Producer PR base | [044020f44b36930b863b930f3ee8fa1e9f750469](https://github.com/ruby-concurrency/concurrent-ruby/commit/044020f44b36930b863b930f3ee8fa1e9f750469) |
| Producer PR head | [9857ee40aff02516fd89a1be11169bfb8c38e136](https://github.com/ruby-concurrency/concurrent-ruby/commit/9857ee40aff02516fd89a1be11169bfb8c38e136) |
| Downstream before fix | [ae5825932bd0ec73dd98d389bf7b4b7cf9197cc7](https://github.com/chocoby/jp_prefecture/commit/ae5825932bd0ec73dd98d389bf7b4b7cf9197cc7) |
| Downstream fix head | [3feac61a67221f7659374c2ea0dd618cb253a5c1](https://github.com/chocoby/jp_prefecture/commit/3feac61a67221f7659374c2ea0dd618cb253a5c1) |
| Commitkin adapter and native engine | `c080c074051911c0ee769b0c5957036afb982129`, adapter Git blob `18921e20c05aed3d7bab36dea244d5b205f8d5e1` |

GitHub records `9857ee4` as the PR head. Commitkin’s older fixture names the merge commit `d7ce956`. Both have tree `8c3aa89701e2ffa341c70a73900002831f5011af`. The producer change merged October 7, 2024, shipped in version 1.3.5 on January 15, 2025, and jp_prefecture merged its fix on February 22, 2025. Both producer snapshots still declare version 1.3.4. [PR metadata](https://api.github.com/repos/ruby-concurrency/concurrent-ruby/pulls/1062) · [Release](https://rubygems.org/gems/concurrent-ruby/versions/1.3.5) · [Fix PR metadata](https://api.github.com/repos/chocoby/jp_prefecture/pulls/72)

The script verifies the input SHA-256 checksums and commit IDs stored in each Git archive. It compares the built gem’s SHA-256 with Commitkin’s installed archive fingerprint and checks Bundler’s selected path. In a separate process using the same bundle, the source probe loads the changed logging file and compares its bytes to that commit’s file. All four attempts must have the same non-target dependency fingerprint. Exact hashes are in `observed/results.json`. Each clean run checks the artifacts it actually built, since RubyGem build timestamps can change archive hashes.

The gemspec includes a JRuby jar outside Git. Both builds use the same jar from the checksum-pinned 1.3.3 package, following Commitkin’s replay preparation. The `ext/concurrent-ruby` tree is `6744af5e1ac35cd636e044b04b35c10afb1926c0` at that tag and both PR revisions. Tests ran on CRuby. The published 1.3.4 package is present to seed the downstream lock. Commitkin substitutes the per-revision build for testing. [Producer gemspec](https://github.com/ruby-concurrency/concurrent-ruby/blob/9857ee40aff02516fd89a1be11169bfb8c38e136/concurrent-ruby.gemspec) · [Jar seed](https://rubygems.org/gems/concurrent-ruby/versions/1.3.3)

The input gem files were checked against their RubyGems release SHA-256 values before packaging. The Dockerfile pins the linux/amd64 Ruby image manifest by digest. The original Git archives retain their upstream licenses, and packaged gems retain their distributed metadata and contents.
