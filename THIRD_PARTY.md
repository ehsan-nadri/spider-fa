# Third-party credits

- [Alpha Cephei, Vosk API](https://github.com/alphacep/vosk-api) provides speech recognition under [Apache License 2.0](https://github.com/alphacep/vosk-api/blob/master/COPYING). The CLI uses vosk 0.3.45. Android uses com.alphacephei:vosk-android:0.3.47.
- [vosk-model-small-fa-0.42](https://alphacephei.com/vosk/models) is the upstream Persian model listed under Apache License 2.0. The download script verifies the archive, omits the upstream test directory and adds a cache identifier for Android. The model weights are unchanged.
- [jsonschema](https://github.com/python-jsonschema/jsonschema) is used for testing. FFmpeg is an optional external conversion tool.

The repository distributes source only. Before redistributing an APK or packaged runtime, include required licenses and notices for the model and all bundled dependencies, including native libraries and JNA.
