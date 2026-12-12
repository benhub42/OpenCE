# Android releases of the cheats fork

The Android builds of `benhub42/OpenCE` use one permanent signing key stored
in GitHub Actions. The computer that starts a build does not need a copy of
the key.

The repository secrets `ANDROID_KEYSTORE_BASE64` and
`ANDROID_KEYSTORE_PASSWORD` hold the PKCS12 keystore and its password. Its
key alias is `halo`. The repository variable `ANDROID_SIGNING_CERT_SHA256`
records the public certificate's SHA-256 fingerprint; the workflow checks
the release APK against it. Keep a private backup of the keystore and
password outside the repository, and reuse them when moving environments.
GitHub cannot export stored secrets.

## Build from any environment

In GitHub, open **Actions > Build > Run workflow**, select the branch with
the cheats, and enable **Build only Android**. The same build can be
started from a terminal signed into GitHub:

```sh
gh workflow run build.yml --repo benhub42/OpenCE --ref <branch> -f android_only=true
```

This mode requires the permanent key and expected certificate. When the run
passes, download the `halo-android-release` artifact. Its `app-release.apk`
is the optimized, signed APK; keep the license files with any distribution.
Publish testing builds as GitHub prereleases, with the APK, a ZIP containing
the APK and license files, and `SHA256SUMS`. The release's tag must identify
the exact commit built by that run.

## Install and update

The first build signed with this key may have a different signature from
an existing debug build or an upstream release. Android refuses an update
with a different signature. Before removing an old installation, back up
its game data and saved games as described in the
[Android guide](../port/android/README.md#build-and-install-the-app).

Future APKs signed with this key can install over this fork's signed
release. Prereleases are updated by downloading and installing their APK;
they do not enable the upstream automatic updater. Test gameplay on a
device before treating a prerelease as stable.
