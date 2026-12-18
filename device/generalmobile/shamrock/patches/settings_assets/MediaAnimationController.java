/*
 * Copyright (C) 2019 The Android Open Source Project
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *      http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

package com.android.settings.widget;

import android.content.ContentResolver;
import android.content.Context;
import android.graphics.SurfaceTexture;
import android.media.MediaPlayer;
import android.net.Uri;
import android.os.Handler;
import android.os.HandlerThread;
import android.os.Looper;
import android.view.Surface;
import android.view.TextureView;
import android.view.View;

/**
 * Async MediaPlayer animation controller: prepares MP4 off the main thread so
 * Settings never ANRs on slow media startup; shows the preview until ready.
 */
class MediaAnimationController implements VideoPreference.AnimationController {
    private final Object mLock = new Object();
    private final Context mContext;
    private final int mVideoId;
    private final HandlerThread mThread;
    private final Handler mBgHandler;
    private final Handler mMainHandler = new Handler(Looper.getMainLooper());
    private MediaPlayer mMediaPlayer;
    private boolean mReleased;
    private boolean mPlaying;
    private boolean mVideoReady;
    private boolean mFrameRendered;
    private int mVideoWidth;
    private int mVideoHeight;
    private int mDuration;
    private Surface mSurface;
    private SurfaceTexture mPendingSurfaceTexture;
    private TextureView mVideo;
    private View mPreview;
    private View mPlayButton;

    MediaAnimationController(Context context, int videoId) {
        Context app = context.getApplicationContext();
        mContext = app != null ? app : context;
        mVideoId = videoId;
        mThread = new HandlerThread("MediaAnimationController");
        mThread.start();
        mBgHandler = new Handler(mThread.getLooper());
        mBgHandler.post(this::prepareMedia);
    }

    private void prepareMedia() {
        MediaPlayer mp = null;
        try {
            final Uri videoPath = new Uri.Builder()
                    .scheme(ContentResolver.SCHEME_ANDROID_RESOURCE)
                    .authority(mContext.getPackageName())
                    .appendPath(String.valueOf(mVideoId))
                    .build();
            mp = new MediaPlayer();
            mp.setDataSource(mContext, videoPath);
            mp.setLooping(true);
            mp.setOnInfoListener((mediaPlayer, what, extra) -> {
                if (what == MediaPlayer.MEDIA_INFO_VIDEO_RENDERING_START) {
                    mMainHandler.post(this::onPlaybackStarted);
                }
                return false;
            });
            mp.setOnErrorListener((mediaPlayer, what, extra) -> {
                synchronized (mLock) {
                    mPlaying = false;
                    mVideoReady = false;
                    mFrameRendered = false;
                }
                mMainHandler.post(this::onPlaybackError);
                return true;
            });
            mp.prepare();
            boolean released;
            synchronized (mLock) {
                released = mReleased;
                if (!released) {
                    mMediaPlayer = mp;
                    mVideoReady = true;
                    mVideoWidth = mp.getVideoWidth();
                    mVideoHeight = mp.getVideoHeight();
                    mDuration = mp.getDuration();
                }
            }
            if (released) {
                try {
                    mp.release();
                } catch (Exception ignored) {
                }
                return;
            }
            applySurfaceAndStartLocked();
        } catch (Exception e) {
            if (mp != null) {
                try {
                    mp.release();
                } catch (Exception ignored) {
                }
            }
            synchronized (mLock) {
                mVideoReady = false;
            }
        }
    }

    @Override
    public int getVideoWidth() {
        synchronized (mLock) {
            return mVideoWidth;
        }
    }

    @Override
    public int getVideoHeight() {
        synchronized (mLock) {
            return mVideoHeight;
        }
    }

    @Override
    public void pause() {
        if (mBgHandler != null) {
            mBgHandler.post(this::pauseLocked);
        }
    }

    @Override
    public void start() {
        if (mBgHandler != null) {
            mBgHandler.post(this::startLocked);
        }
    }

    @Override
    public boolean isPlaying() {
        synchronized (mLock) {
            return mPlaying;
        }
    }

    @Override
    public int getDuration() {
        synchronized (mLock) {
            return mDuration;
        }
    }

    private void startLocked() {
        synchronized (mLock) {
            if (!mReleased && mMediaPlayer != null && mVideoReady && mSurface != null) {
                try {
                    if (!mPlaying) {
                        mMediaPlayer.start();
                        mPlaying = true;
                    }
                } catch (Exception ignored) {
                }
            }
        }
    }

    private void pauseLocked() {
        boolean paused = false;
        synchronized (mLock) {
            if (!mReleased && mMediaPlayer != null && mPlaying) {
                try {
                    mMediaPlayer.pause();
                    mPlaying = false;
                    mFrameRendered = false;
                    paused = true;
                } catch (Exception ignored) {
                }
            }
        }
        if (paused) {
            mMainHandler.post(this::onPlaybackPaused);
        }
    }

    private void onPlaybackStarted() {
        synchronized (mLock) {
            if (mReleased) {
                return;
            }
            mFrameRendered = true;
        }
        if (mPreview != null) {
            mPreview.setVisibility(View.GONE);
        }
        if (mPlayButton != null) {
            mPlayButton.setVisibility(View.GONE);
        }
    }

    private void onPlaybackError() {
        synchronized (mLock) {
            if (mReleased) {
                return;
            }
            mFrameRendered = false;
        }
        if (mPreview != null) {
            mPreview.setVisibility(View.VISIBLE);
        }
        if (mPlayButton != null) {
            mPlayButton.setVisibility(View.GONE);
        }
    }

    private void onPlaybackPaused() {
        synchronized (mLock) {
            if (mReleased) {
                return;
            }
        }
        if (mPreview != null) {
            mPreview.setVisibility(View.VISIBLE);
        }
        if (mPlayButton != null) {
            mPlayButton.setVisibility(View.VISIBLE);
        }
    }

    private void applySurfaceAndStartLocked() {
        synchronized (mLock) {
            if (mReleased || mMediaPlayer == null) {
                return;
            }
            if (mPendingSurfaceTexture != null) {
                if (mSurface != null) {
                    try {
                        mSurface.release();
                    } catch (Exception ignored) {
                    }
                    mSurface = null;
                }
                mSurface = new Surface(mPendingSurfaceTexture);
                mPendingSurfaceTexture = null;
                try {
                    mMediaPlayer.setSurface(mSurface);
                } catch (Exception ignored) {
                }
            }
            if (mSurface != null && mVideoReady) {
                try {
                    if (!mPlaying) {
                        mMediaPlayer.start();
                        mPlaying = true;
                    }
                } catch (Exception ignored) {
                }
            }
        }
    }

    @Override
    public void attachView(TextureView video, View preview, View playButton) {
        mVideo = video;
        mPreview = preview;
        mPlayButton = playButton;
        final boolean frameRendered;
        synchronized (mLock) {
            frameRendered = mFrameRendered;
        }
        if (preview != null) {
            preview.setVisibility(frameRendered ? View.GONE : View.VISIBLE);
            preview.setOnClickListener(v -> togglePlayback());
        }
        if (playButton != null) {
            playButton.setVisibility(View.GONE);
            playButton.setOnClickListener(v -> togglePlayback());
        }
        if (video != null) {
            video.setVisibility(View.VISIBLE);
            video.setSurfaceTextureListener(new TextureView.SurfaceTextureListener() {
                @Override
                public void onSurfaceTextureAvailable(SurfaceTexture st, int w, int h) {
                    provideSurface(st);
                }

                @Override
                public void onSurfaceTextureSizeChanged(SurfaceTexture st, int w, int h) {
                }

                @Override
                public boolean onSurfaceTextureDestroyed(SurfaceTexture st) {
                    synchronized (mLock) {
                        mPendingSurfaceTexture = null;
                        mFrameRendered = false;
                        if (mSurface != null) {
                            try {
                                mSurface.release();
                            } catch (Exception ignored) {
                            }
                            mSurface = null;
                        }
                    }
                    if (preview != null) {
                        preview.setVisibility(View.VISIBLE);
                    }
                    return true;
                }

                @Override
                public void onSurfaceTextureUpdated(SurfaceTexture st) {
                    boolean showFirstFrame;
                    synchronized (mLock) {
                        showFirstFrame = mPlaying && mVideoReady && !mFrameRendered
                                && !mReleased;
                    }
                    if (showFirstFrame) {
                        mMainHandler.post(MediaAnimationController.this::onPlaybackStarted);
                    }
                }
            });
            if (video.isAvailable() && video.getSurfaceTexture() != null) {
                provideSurface(video.getSurfaceTexture());
            }
            video.setOnClickListener(v -> togglePlayback());
        }
    }

    private void provideSurface(SurfaceTexture st) {
        synchronized (mLock) {
            mPendingSurfaceTexture = st;
        }
        if (mBgHandler != null) {
            mBgHandler.post(this::applySurfaceAndStartLocked);
        }
    }

    private void togglePlayback() {
        if (mBgHandler == null) {
            return;
        }
        mBgHandler.post(() -> {
            final boolean playing;
            synchronized (mLock) {
                playing = mPlaying;
            }
            if (playing) {
                pauseLocked();
            } else {
                startLocked();
            }
        });
    }

    @Override
    public void release() {
        synchronized (mLock) {
            mReleased = true;
        }
        if (mBgHandler == null) {
            return;
        }
        mBgHandler.post(() -> {
            MediaPlayer mp;
            Surface surface;
            synchronized (mLock) {
                mp = mMediaPlayer;
                mMediaPlayer = null;
                mPlaying = false;
                mVideoReady = false;
                mFrameRendered = false;
                surface = mSurface;
                mSurface = null;
                mPendingSurfaceTexture = null;
            }
            if (mp != null) {
                try {
                    mp.stop();
                } catch (Exception ignored) {
                }
                try {
                    mp.reset();
                } catch (Exception ignored) {
                }
                try {
                    mp.release();
                } catch (Exception ignored) {
                }
            }
            if (surface != null) {
                try {
                    surface.release();
                } catch (Exception ignored) {
                }
            }
            mThread.quitSafely();
        });
    }
}
