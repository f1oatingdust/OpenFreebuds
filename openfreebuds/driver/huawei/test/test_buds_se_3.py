"""
Unit tests for HUAWEI FreeBuds SE 3 driver.

All request/response byte pairs below are real traffic captured from hardware
(model BTFT0016L, firmware 1.0.1.203).

Note: the SE 3 firmware answers with the full parameter set regardless of which
parameter ids were requested, so a read request for params [1, 2] still yields
params 1..5.
"""
import pytest

from openfreebuds.driver import DEVICE_TO_DRIVER_MAP, is_device_supported
from openfreebuds.driver.huawei.driver.debug import FbDriverHuaweiGenericFixture
from openfreebuds.driver.huawei.driver.per_model import OfbDriverHuaweiSe3
from openfreebuds.driver.huawei.handler import (OfbHuaweiActionDoubleTapHandler,
                                                OfbHuaweiActionLongTapSplitHandler,
                                                OfbHuaweiActionTripleTapHandler,
                                                OfbHuaweiEqualizerPresetHandler,
                                                OfbHuaweiLowLatencyPreferenceHandler)

GET_DOUBLE = bytes.fromhex("5a000700012001000200e897")
RESP_DOUBLE = bytes.fromhex("5a0015000120010101020101030400010207040100050100d3")
GET_TRIPLE = bytes.fromhex("5a0007000126010002002512")
RESP_TRIPLE = bytes.fromhex("5a000e00012601010202010203030207ff40")
GET_LONG = bytes.fromhex("5a0007002b170100020030a7")
RESP_LONG = bytes.fromhex("5a0018002b170101ff0201ff03031213ff0401ff0501ff060200ff08")
GET_EQ = bytes.fromhex("5a0013002b4a01000200030004000500060007000800e90c")
RESP_EQ = bytes.fromhex("5a000f002b4a01010102010103040102030947")
GET_LL = bytes.fromhex("5a0005002b6c0200b820")
RESP_LL = bytes.fromhex("5a0006002b6c020100ed")

SET_DOUBLE_NEXT = bytes.fromhex("5a000600011f01010203c1")
RESP_DOUBLE_SET = bytes.fromhex("5a000600011f0301004d")
SET_LONG_VOLUP = bytes.fromhex("5a0006002b16010112ac9d")
RESP_LONG_SET = bytes.fromhex("5a0006002b16030100f0")
SET_LL_ON = bytes.fromhex("5a0006002b6c010101a411")
RESP_LL_SET = bytes.fromhex("5a0009002b6c7f04000186a0a4")


def test_se3_is_registered():
    assert is_device_supported("HUAWEI FreeBuds SE 3") is True
    assert DEVICE_TO_DRIVER_MAP["HUAWEI FreeBuds SE 3"] is OfbDriverHuaweiSe3


def test_se3_does_not_shadow_neighbours():
    assert DEVICE_TO_DRIVER_MAP["HUAWEI FreeBuds SE 2"] is not OfbDriverHuaweiSe3
    assert DEVICE_TO_DRIVER_MAP["HUAWEI FreeBuds SE 4 ANC"] is not OfbDriverHuaweiSe3


def _long_tap_handler():
    return OfbHuaweiActionLongTapSplitHandler(
        w_left=True, w_right=True, w_anc=False, w_in_call=True,
        options_map={
            -1: "tap_action_off",
            18: "tap_action_vol_up",
            19: "tap_action_vol_down",
        },
    )


@pytest.mark.asyncio
async def test_se3_gestures_read():
    driver = FbDriverHuaweiGenericFixture(
        handlers=[
            OfbHuaweiActionDoubleTapHandler(w_in_call=True),
            OfbHuaweiActionTripleTapHandler(),
            _long_tap_handler(),
        ],
        package_response_model={
            GET_DOUBLE: [RESP_DOUBLE],
            GET_TRIPLE: [RESP_TRIPLE],
            GET_LONG: [RESP_LONG],
        },
    )
    await driver.start()

    assert await driver.get_property("action", "double_tap_left") == "tap_action_pause"
    assert await driver.get_property("action", "double_tap_right") == "tap_action_pause"
    assert await driver.get_property("action", "double_tap_in_call") == "tap_action_answer"
    assert await driver.get_property("action", "double_tap_options") == \
        "tap_action_assistant,tap_action_pause,tap_action_next,tap_action_prev"

    assert await driver.get_property("action", "triple_tap_left") == "tap_action_next"
    assert await driver.get_property("action", "triple_tap_right") == "tap_action_next"
    assert await driver.get_property("action", "triple_tap_options") == \
        "tap_action_next,tap_action_prev,tap_action_off"

    # SE 3 reports -1/18/19 for long tap, not the ANC-centric default set
    assert await driver.get_property("action", "long_tap_left") == "tap_action_off"
    assert await driver.get_property("action", "long_tap_right") == "tap_action_off"
    assert await driver.get_property("action", "long_tap_options") == \
        "tap_action_off,tap_action_vol_up,tap_action_vol_down"


@pytest.mark.asyncio
async def test_se3_long_tap_in_call_reads_param_4():
    # param 4 = -1 (off), param 6 = 00 ff
    driver = FbDriverHuaweiGenericFixture(
        handlers=[_long_tap_handler()],
        package_response_model={GET_LONG: [RESP_LONG]},
    )
    await driver.start()
    assert await driver.get_property("action", "long_tap_in_call") == "tap_action_off"


@pytest.mark.asyncio
async def test_se3_double_tap_write():
    driver = FbDriverHuaweiGenericFixture(
        handlers=[OfbHuaweiActionDoubleTapHandler(w_in_call=True)],
        package_response_model={
            GET_DOUBLE: [RESP_DOUBLE],
            SET_DOUBLE_NEXT: [RESP_DOUBLE_SET],
        },
    )
    await driver.start()
    await driver.set_property("action", "double_tap_left", "tap_action_next")
    assert await driver.get_property("action", "double_tap_left") == "tap_action_next"
    assert ('send', SET_DOUBLE_NEXT) in driver.package_log


@pytest.mark.asyncio
async def test_se3_long_tap_write_volume():
    driver = FbDriverHuaweiGenericFixture(
        handlers=[_long_tap_handler()],
        package_response_model={
            GET_LONG: [RESP_LONG],
            SET_LONG_VOLUP: [RESP_LONG_SET],
        },
    )
    await driver.start()
    await driver.set_property("action", "long_tap_left", "tap_action_vol_up")
    assert await driver.get_property("action", "long_tap_left") == "tap_action_vol_up"
    assert ('send', SET_LONG_VOLUP) in driver.package_log


@pytest.mark.asyncio
async def test_se3_equalizer_read():
    driver = FbDriverHuaweiGenericFixture(
        handlers=[OfbHuaweiEqualizerPresetHandler(w_presets={
            1: "default", 2: "hardbass", 3: "treble", 9: "voices",
        })],
        package_response_model={GET_EQ: [RESP_EQ]},
    )
    await driver.start()
    assert await driver.get_property("sound", "equalizer_preset") == "equalizer_preset_default"
    assert await driver.get_property("sound", "equalizer_preset_options") == (
        "equalizer_preset_default,equalizer_preset_hardbass,"
        "equalizer_preset_treble,equalizer_preset_voices"
    )


@pytest.mark.asyncio
async def test_se3_low_latency():
    driver = FbDriverHuaweiGenericFixture(
        handlers=[OfbHuaweiLowLatencyPreferenceHandler()],
        package_response_model={
            GET_LL: [RESP_LL],
            SET_LL_ON: [RESP_LL_SET],
        },
    )
    await driver.start()
    assert await driver.get_property("config", "low_latency") == "false"

    driver.package_response_model[GET_LL] = [
        bytes.fromhex("5a0006002b6c020101e3")
    ]
    await driver.set_property("config", "low_latency", "true")
    assert await driver.get_property("config", "low_latency") == "true"
    assert ('send', SET_LL_ON) in driver.package_log
