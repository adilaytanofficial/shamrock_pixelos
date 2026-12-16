package com.shamrock.googleweather;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;

public class WeatherActivity extends Activity {
    private static final String WEATHER_URL =
            "https://www.google.com/search?q=weather&hl=tr&gl=tr";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(WEATHER_URL)));
        } catch (Exception ignored) {
        }
        finish();
    }
}
