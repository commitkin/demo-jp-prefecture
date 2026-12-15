set -eu
cd replay/packages
sha256sum -c ../SHA256SUMS
jar=lib/concurrent-ruby/concurrent/concurrent_ruby.jar
donor=concurrent-ruby-1.3.3.gem
tar -xOf "$donor" data.tar.gz | tar -xzOf - "$jar" > /opt/concurrent_ruby.jar
echo "1b67792ee8e0177bbb8ed1244fad56478828e7aed1bdc1e362cbe4d214b97eb4  /opt/concurrent_ruby.jar" | sha256sum -c -
set --
for package in *.gem; do
  if [ "$package" != "$donor" ]; then
    set -- "$@" "$PWD/$package"
  fi
done
gem install --local --no-document --ignore-dependencies "$@"
