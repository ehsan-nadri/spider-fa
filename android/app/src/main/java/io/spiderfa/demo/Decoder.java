package io.spiderfa.demo;

import java.io.*;
import org.json.*;
import org.vosk.*;

final class Decoder {
    static final String MODEL = "vosk-model-small-fa-0.42";
    private final JSONArray segments = new JSONArray();
    private final StringBuilder raw = new StringBuilder();
    private long start, bytes;

    private void append(String result) throws JSONException {
        String text = new JSONObject(result).getString("text").trim();
        if (!text.isEmpty()) {
            if (raw.length() > 0) raw.append('\n');
            raw.append(text);
            segments.put(new JSONObject().put("from_ms", start).put("to_ms", bytes / 32)
                .put("speaker", JSONObject.NULL).put("text", text));
        }
        start = bytes / 32;
    }

    private static long size(DataInputStream in) throws IOException {
        return Integer.toUnsignedLong(Integer.reverseBytes(in.readInt()));
    }

    // RIFF chunk names are big endian tags. PCM fields are little endian.
    private static long header(DataInputStream in) throws IOException {
        if (in.readInt() != 0x52494646) throw new IOException();
        size(in);
        if (in.readInt() != 0x57415645) throw new IOException();
        boolean pcm = false;
        while (true) {
            int id = in.readInt();
            long n = size(in);
            if (id == 0x64617461) {
                if (!pcm || n == 0 || n % 2 != 0) throw new IOException();
                return n;
            }
            if (n > 16777216) throw new IOException();
            if (id == 0x666d7420) {
                if (n < 16 || Short.reverseBytes(in.readShort()) != 1 ||
                    Short.reverseBytes(in.readShort()) != 1 || size(in) != 16000 ||
                    size(in) != 32000 || Short.reverseBytes(in.readShort()) != 2 ||
                    Short.reverseBytes(in.readShort()) != 16) throw new IOException();
                pcm = true;
                n -= 16;
            }
            int skip = (int)(n + n % 2);
            if (in.skipBytes(skip) != skip) throw new IOException();
        }
    }

    String run(DataInputStream in, Model model) throws Exception {
        long remaining = header(in);
        try (Recognizer r = new Recognizer(model, 16000f)) {
            byte[] block = new byte[3200];
            while (remaining > 0) {
                if (Thread.currentThread().isInterrupted()) throw new InterruptedException();
                int count = (int)Math.min(remaining, block.length);
                in.readFully(block, 0, count);
                remaining -= count;
                bytes += count;
                if (r.acceptWaveForm(block, count)) append(r.getResult());
            }
            append(r.getFinalResult());
        }
        String normalized = raw.toString().replace('ي','ی').replace('ك','ک')
            .replaceAll("[ـ\\u064B-\\u065F\\u0670]", "").replaceAll("[\\p{Z}\\s]+", " ").trim();
        return new JSONObject().put("schema","net/1").put("language","fa").put("source","wav")
            .put("engine","vosk").put("model",MODEL).put("duration_ms",bytes / 32)
            .put("raw_transcript",raw.toString()).put("normalized_text",normalized)
            .put("segments",segments).toString(2);
    }
}
