package com.shamrock.dolbyatmos;

import android.content.Intent;
import android.service.quicksettings.Tile;
import android.service.quicksettings.TileService;

public class DolbyTileService extends TileService {
    @Override
    public void onStartListening() {
        super.onStartListening();
        updateTile();
    }

    @Override
    public void onClick() {
        super.onClick();
        boolean enabled = !DolbyAtmosService.prefs(this)
                .getBoolean(DolbyAtmosService.KEY_ENABLED, true);
        DolbyAtmosService.prefs(this).edit()
                .putBoolean(DolbyAtmosService.KEY_ENABLED, enabled).apply();
        try {
            startService(new Intent(this, DolbyAtmosService.class)
                    .setAction(DolbyAtmosService.ACTION_REFRESH));
        } catch (Exception ignored) {
        }
        updateTile();
    }

    private void updateTile() {
        Tile tile = getQsTile();
        if (tile == null) return;
        boolean enabled = DolbyAtmosService.prefs(this)
                .getBoolean(DolbyAtmosService.KEY_ENABLED, true);
        tile.setState(enabled ? Tile.STATE_ACTIVE : Tile.STATE_INACTIVE);
        tile.setLabel(getString(R.string.app_name));
        tile.setSubtitle(getString(enabled ? R.string.state_on : R.string.state_off));
        tile.updateTile();
    }
}
