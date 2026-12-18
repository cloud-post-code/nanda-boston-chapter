# Chapter node: Sharath's nanda-chapter-kit, unmodified, at a pinned commit.
# To upgrade, change KIT_COMMIT. State (SQLite, chapter key) lives on the /data volume.
FROM python:3.12-slim
ARG KIT_COMMIT=7063d543370add25a83aa44d015d666abc3e443b

# git: the kit and one of its dependencies install from pinned commits.
RUN apt-get update \
 && apt-get install -y --no-install-recommends git \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --system --uid 10001 --home-dir /data --shell /usr/sbin/nologin chapter

RUN pip install --no-cache-dir \
    "nanda-chapter-kit @ git+https://github.com/Sharathvc23/nanda-chapter-kit@${KIT_COMMIT}"

COPY entrypoint.sh /usr/local/bin/chapter-entrypoint
RUN chmod 0755 /usr/local/bin/chapter-entrypoint

ENV CHAPTER_HOME=/data \
    PYTHONUNBUFFERED=1 \
    PORT=8080
EXPOSE 8080
ENTRYPOINT ["chapter-entrypoint"]
