require "digest"
require "json"
require "concurrent/concern/logging"

gem = Gem.loaded_specs.fetch("concurrent-ruby")
relative = "lib/concurrent-ruby/concurrent/concern/logging.rb"
loaded = $LOADED_FEATURES.find { |file| file.end_with?("/" + relative) }
abort "loaded feature differs from selected gem" unless File.realpath(loaded) == File.realpath(File.join(gem.full_gem_path, relative))
checksum = Digest::SHA256.file(loaded).hexdigest
abort "loaded feature differs from producer checkout" unless checksum == ENV.fetch("LOGGING_SHA")
puts "REPLAY_SOURCE " + JSON.generate(version: gem.version.to_s, file: loaded, sha256: checksum)
