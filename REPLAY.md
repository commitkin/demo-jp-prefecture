# jp_prefecture downstream replay

This owner-controlled copy uses the source and tests from jp_prefecture before the project's logger fix. The root Gemfile selects the existing Rails 7.0 appraisal. The reconstructed lock selects Active Record 7.0.8.7, Ruby 3.2.5 and SQLite 1.7.3. The command is `bundle exec rspec`. [Historical consumer](https://github.com/chocoby/jp_prefecture/tree/ae5825932bd0ec73dd98d389bf7b4b7cf9197cc7) · [Historical fix](https://github.com/chocoby/jp_prefecture/pull/72)

The Commitkin workflow builds the prepared Linux image from the public gem packages in `replay/` and supplies its Docker image ID to the generated runner step. It sets CI in the image to enable the project's historical coverage configuration. The producer build restores the jar required by its gemspec from the historical 1.3.3 package. The Actions job requests an identity token for the normal Commitkin execution dispatch. [Generated workflow](https://app.commitkin.com/runner/workflow)

The workflow pins the Linux runner built from [commit 886ebbb](https://github.com/commitkin/commitkin/commit/886ebbb5db56ed00b958a4e56073859cc0b75588) using the project's build flags. The owner must make that runner available at the normal Commitkin release endpoint before verifying this consumer. [Runner fix](https://github.com/commitkin/commitkin/pull/32)
