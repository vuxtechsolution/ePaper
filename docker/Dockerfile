# Build environment for the ePaper firmware.
# The ESP-IDF version is pinned here: change it in one place only.
FROM espressif/idf:v6.1.1

# The repo is mounted at /project. Builds run as the host user, so
# give git (used by ESP-IDF for the app version) permission to read it.
RUN git config --system --add safe.directory '*'
