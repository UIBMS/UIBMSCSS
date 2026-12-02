# CI-003 reusable test dependencies, not a website or a release package.
# Deliberate security refreshes change this recipe (including refresh ID).
FROM node:22.16.0-bookworm-slim AS node
FROM ubuntu:24.04
ARG DEBIAN_FRONTEND=noninteractive
ARG RECIPE_ID
LABEL org.opencontainers.image.source="https://github.com/UIBMS/UIBMSCSS" \
      org.uibms.ci.recipe=$RECIPE_ID
ENV LANG=C.UTF-8 LC_ALL=C.UTF-8 TZ=UTC \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
    PATH=/opt/uibms-python/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    WP_CLI_ALLOW_ROOT=1
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl git zip unzip jq python3 python3-venv \
    libatomic1 libstdc++6 php8.3-cli php8.3-mysql php8.3-mbstring php8.3-gd \
    php8.3-xml php8.3-zip php8.3-curl php8.3-intl \
    && rm -rf /var/lib/apt/lists/*
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules/npm /usr/local/lib/node_modules/npm
RUN ln -s /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
    && ln -s /usr/local/lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx \
    && python3 -m venv /opt/uibms-python \
    && python -m pip install --no-cache-dir playwright==1.65.2 \
    && python -m playwright install --with-deps chromium firefox webkit \
    && apt-get clean && rm -rf /var/lib/apt/lists/* /root/.cache/pip
RUN mkdir -p /opt/uibms-ci /opt/uibms-wordpress \
    && curl --fail --silent --show-error --location --retry 3 \
       https://github.com/wp-cli/wp-cli/releases/download/v2.12.0/wp-cli-2.12.0.phar \
       -o /opt/uibms-ci/wp-cli.phar \
    && echo 'ce34ddd838f7351d6759068d09793f26755463b4a4610a5a5c0a97b68220d85c  /opt/uibms-ci/wp-cli.phar' | sha256sum -c - \
    && php /opt/uibms-ci/wp-cli.phar core download --version=6.9 --path=/opt/uibms-wordpress \
    && php /opt/uibms-ci/wp-cli.phar core verify-checksums --version=6.9 --path=/opt/uibms-wordpress \
    && rm -rf /root/.wp-cli/cache \
    && test ! -f /opt/uibms-wordpress/wp-config.php \
    && printf '%s\n' "$RECIPE_ID" > /opt/uibms-ci/recipe-id
COPY browser-smoke.py /opt/uibms-ci/browser-smoke.py
WORKDIR /work
