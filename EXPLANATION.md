# Task 2: Reproducible Release Build

Upload 2 is the release running in production because all
31 files in that archive match the SHA-256 fingerprints
recorded on prod-api-01. Upload 1 has 28 files with
different hashes and contains two additional files.
The team chat confirms that Lipsa uploaded the first
archive from her laptop, while the CI bot uploaded the
second archive. The production deployment therefore
matches the CI upload rather than the laptop upload.
Initially, two builds of the same source code produced
different SHA-256 fingerprints because the build script
generated a new timestamp and UUID each time.
I replaced the changing timestamp with the documented
release date, and verified that both builds now have
the same timestamp. Reproducible builds are important
because they allow teams to verify that the tested
software is exactly the software being deployed.
