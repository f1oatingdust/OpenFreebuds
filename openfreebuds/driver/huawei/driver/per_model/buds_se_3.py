from openfreebuds.driver.huawei.driver.generic import OfbDriverHuaweiGeneric
from openfreebuds.driver.huawei.handler import *


class OfbDriverHuaweiSe3(OfbDriverHuaweiGeneric):
    """
    HUAWEI FreeBuds SE 3

    Protocol: Huawei SPP, port 1.

    Verified against real hardware (model BTFT0016L, firmware 1.0.1.203,
    hardware "Kila"):

    - 0x0107 device info          : supported
    - 0x0127/0x0108 battery        : supported (left, right, case)
    - 0x0120/0x011f double tap     : supported, incl. in-call action (param 4)
                                     available codes: -1, 0, 1, 2, 7
    - 0x0126/0x0125 triple tap     : supported, no in-call action
                                     available codes: -1, 2, 7
    - 0x2b17/0x2b16 long tap       : supported for both buds and for the
                                     in-call action (param 4), no ANC cycling
                                     available codes: -1, 18, 19
    - 0x2b4a/0x2b49 equalizer      : supported, 4 built-in presets (1, 2, 3, 9),
                                     no custom presets
    - 0x2b6c low latency          : supported

    NOT supported (device does not answer, handlers intentionally omitted so
    their init doesn't waste time timing out):

    - 0x2b19/0x2b18 long tap ANC split (SE 3 has no ANC)
    - 0x2b11/0x2b10 auto pause
    - 0x2b2a/0x2b04 ANC mode
    - 0x2b1f/0x2b1e swipe gestures
    - 0x2b2f dual connect
    - 0x2b28 in-ear state
    """

    def __init__(self, address):
        super().__init__(address)
        self._spp_service_port = 1
        self.handlers = [
            OfbHuaweiLogsHandler(),
            OfbHuaweiInfoHandler(),
            OfbHuaweiBatteryHandler(),
            OfbHuaweiActionDoubleTapHandler(w_in_call=True),
            OfbHuaweiActionTripleTapHandler(),
            OfbHuaweiActionLongTapSplitHandler(
                w_left=True,
                w_right=True,
                w_anc=False,
                w_in_call=True,
                # Device reports these three codes for long tap on both buds
                options_map={
                    -1: "tap_action_off",
                    18: "tap_action_vol_up",
                    19: "tap_action_vol_down",
                },
            ),
            OfbHuaweiEqualizerPresetHandler(w_presets={
                1: "default",
                2: "hardbass",
                3: "treble",
                9: "voices",
            }),
            OfbHuaweiLowLatencyPreferenceHandler(),
        ]
