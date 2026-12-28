package io.spiderfa.demo;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.view.WindowManager;
import android.widget.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.*;
import org.vosk.Model;
import org.vosk.android.StorageService;

public class MainActivity extends Activity {
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private Button pick, save;
    private TextView output;
    private String document;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        LinearLayout panel = new LinearLayout(this);
        panel.setOrientation(LinearLayout.VERTICAL);
        int margin = (int)(24 * getResources().getDisplayMetrics().density);
        panel.setPadding(margin, margin, margin, margin);
        TextView title = new TextView(this);
        title.setText("SPIDER  /  فارسی");
        title.setTextSize(24);
        panel.addView(title);
        pick = new Button(this);
        pick.setText("Choose WAV");
        pick.setOnClickListener(v -> startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT)
            .addCategory(Intent.CATEGORY_OPENABLE).setType("audio/*"), 1));
        panel.addView(pick);
        save = new Button(this);
        save.setText("Save JSON");
        save.setEnabled(false);
        save.setOnClickListener(v -> startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT)
            .setType("application/json").putExtra(Intent.EXTRA_TITLE,"transcript.json"), 2));
        panel.addView(save);
        ScrollView scroll = new ScrollView(this);
        output = new TextView(this);
        output.setText("Choose a local 16 kHz mono PCM WAV you have permission to transcribe. Select a local folder when saving.");
        output.setTextSize(16);
        scroll.addView(output);
        panel.addView(scroll);
        setContentView(panel);
    }

    @Override protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (result != RESULT_OK || data == null || data.getData() == null) return;
        Uri uri = data.getData();
        pick.setEnabled(false);
        save.setEnabled(false);
        if (request == 1) document = null;
        String existing = document;
        output.setText(request == 1 ? "Transcribing offline…" : "Saving…");
        worker.execute(() -> {
            try {
                if (request == 1) {
                    try (DataInputStream in = new DataInputStream(new BufferedInputStream(
                            getContentResolver().openInputStream(uri)));
                         Model model = new Model(StorageService.sync(this, Decoder.MODEL, "model"))) {
                        finishWork(new Decoder().run(in, model), null);
                    }
                } else {
                    try (OutputStream out = getContentResolver().openOutputStream(uri, "wt")) {
                        out.write(existing.getBytes(StandardCharsets.UTF_8));
                    }
                    finishWork(existing, "Saved");
                }
            } catch (Exception | LinkageError error) {
                finishWork(existing, request == 1 ? "Cannot transcribe. Check the file format and model." : "Save failed");
            }
        });
    }

    private void finishWork(String json, String message) {
        runOnUiThread(() -> {
            if (isDestroyed()) return;
            document = json;
            pick.setEnabled(true);
            save.setEnabled(json != null);
            output.setText(json == null ? message : json);
            if (message != null) Toast.makeText(this, message, Toast.LENGTH_SHORT).show();
        });
    }

    @Override protected void onDestroy() {
        worker.shutdownNow();
        super.onDestroy();
    }
}
