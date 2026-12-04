package org.operationsteeltide;

import android.app.AlertDialog;
import android.os.Bundle;
import android.util.Log;
import org.kivy.android.PythonActivity;

public class DiagnosticActivity extends PythonActivity {
    private void showFatal(String title, Throwable error) {
        final String detail = Log.getStackTraceString(error);
        Log.e("Heaven3DProbe", title, error);
        runOnUiThread(() -> {
            try {
                new AlertDialog.Builder(this)
                    .setTitle(title)
                    .setMessage(detail.length() > 5000 ? detail.substring(0, 5000) : detail)
                    .setCancelable(false)
                    .setPositiveButton("Close", (dialog, which) -> finish())
                    .show();
            } catch (Throwable dialogError) {
                Log.e("Heaven3DProbe", "Could not display fatal dialog", dialogError);
            }
        });
    }

    @Override
    public void onCreate(Bundle state) {
        Log.i("Heaven3DProbe", "JAVA_ACTIVITY_CREATE");
        Thread.setDefaultUncaughtExceptionHandler((thread, error) ->
            showFatal("Android startup crashed on " + thread.getName(), error)
        );
        try {
            super.onCreate(state);
            Log.i("Heaven3DProbe", "PYTHON_ACTIVITY_SUPER_RETURNED");
        } catch (Throwable error) {
            showFatal("Android activity startup failed", error);
        }
    }
}
