/*
 * SPDX-License-Identifier: Apache-2.0
 *
 * ims_rtp_daemon's blobs come from different releases: lib-rtpcore.so and lib-dplmedia.so
 * import video-telephony feedback functions that none of the other libraries provide, so
 * the daemon cannot be linked. These do nothing and report success. Both libraries carry a
 * DT_NEEDED on this one (patchelf --add-needed); LD_PRELOAD from init was not honoured.
 */

int _ZN6vendor3qti13imsrtpservice4V1_014implementation16MediaRTPListener18s_SendLteCellHOIndEv(void) { return 0; }
int _ZN6vendor3qti13imsrtpservice4V1_014implementation16MediaRTPListener18s_SetHandoffStatusENS2_21ImsVideoHandoffStatusENS2_10ImsRatTypeE(void) { return 0; }
int _ZN6vendor3qti13imsrtpservice4V1_014implementation16MediaRTPListener19s_SendRanBitRateIndERKNS2_22ImsVideoRanBitRateInfoE(void) { return 0; }
int _ZN6vendor3qti13imsrtpservice4V1_014implementation16MediaRTPListener25s_SendRanBitRateQueryRespEb(void) { return 0; }
int qpRTPSendINFO2VCEL(void) { return 0; }
int qpRTPSendTxRRINFO2VCEL(void) { return 0; }
int qpRTPVideoH264LtrReq(void) { return 0; }
