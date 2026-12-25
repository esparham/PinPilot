# The generated dashboard is static and can be shared by both packages.
FROM --platform=$BUILDPLATFORM node:22-trixie-slim AS frontend
WORKDIR /src/frontend
COPY LICENSE /src/LICENSE
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/nuxt.config.ts ./
COPY frontend/app ./app
COPY frontend/i18n ./i18n
COPY frontend/public ./public
COPY backend/plugins /src/backend/plugins
ARG PINPILOT_REPOSITORY_URL
RUN npm run build

FROM debian:trixie-slim AS package
ARG TARGETARCH
RUN export DEBIAN_FRONTEND=noninteractive \
    && apt-get update \
    && apt-get install -y --no-install-recommends build-essential ca-certificates xz-utils \
        python3-dev python3-pip python3-venv rsync swig \
    && if [ "$TARGETARCH" = arm ]; then \
        apt-get install -y --no-install-recommends cargo libffi-dev libssl-dev pkg-config; \
    fi \
    && rm -rf /var/lib/apt/lists/*
COPY LICENSE /src/LICENSE
COPY backend /src/backend
COPY deploy /src/deploy
COPY frontend/app/assets/licenses/gpiozero.txt /src/frontend/app/assets/licenses/gpiozero.txt
COPY --from=frontend /src/frontend/.output/public /dashboard
ARG VERSION
WORKDIR /packages
RUN set -eu; \
    /src/deploy/build-deb.sh "$VERSION" /dashboard; \
    arch=$(dpkg --print-architecture); \
    deb="pinpilot_${VERSION}_${arch}.deb"; \
    test "$(dpkg-deb -f "$deb" Architecture)" = "$arch"; \
    test "$(dpkg-deb -f "$deb" Version)" = "$VERSION"; \
    dpkg-deb -x "$deb" /check; \
    cd /check/usr/lib/pinpilot; \
    test -s frontend/.output/public/index.html; \
    PINPILOT_GPIO_MODE=mock .venv/bin/python -c \
        'import sys, lgpio, quickjs, spidev; from backend.main import api; assert api.version == sys.argv[1]' "$VERSION"

FROM scratch
COPY --from=package /packages/ /
