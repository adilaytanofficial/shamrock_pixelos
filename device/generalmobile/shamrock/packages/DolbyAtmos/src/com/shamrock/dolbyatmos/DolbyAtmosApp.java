package com.shamrock.dolbyatmos;

import android.app.Application;
import android.content.Intent;

public class DolbyAtmosApp extends Application {
    @Override
    public void onCreate() {
        super.onCreate();
        try {
            startService(new Intent(this, DolbyAtmosService.class));
        } catch (Exception ignored) {
        }
    }
}
