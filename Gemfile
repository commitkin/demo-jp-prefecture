# Commitkin's Ruby suite expects a root Gemfile. Select the downstream CI matrix entry.
ENV["CI"] = "true"
if __dir__ == "/work" && File.file?("/inputs/source.tar") && !File.exist?("/opt/concurrent_ruby.jar")
  system("sh", "replay/prepare.sh", exception: true)
  Gem::Specification.reset
end

eval_gemfile "gemfiles/rails70.gemfile"
