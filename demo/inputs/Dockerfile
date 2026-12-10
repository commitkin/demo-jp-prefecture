FROM ruby:3.2.5-bookworm@sha256:3fbd1ad7ccbc28352d7aae0f13986b15ee82b4f3335c1da047d7b7a790848544
COPY packages/ /opt/packages/
WORKDIR /opt
RUN gem unpack /opt/packages/concurrent-ruby-1.3.3.gem && \
    cp concurrent-ruby-1.3.3/lib/concurrent-ruby/concurrent/concurrent_ruby.jar /opt/concurrent_ruby.jar && \
    rm -rf concurrent-ruby-1.3.3 /opt/packages/concurrent-ruby-1.3.3.gem && \
    gem install --local --no-document --ignore-dependencies /opt/packages/*.gem && rm -rf /opt/packages
COPY suite.rb /suite.rb
