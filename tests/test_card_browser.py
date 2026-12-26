"""Exercise the standalone Lovelace resource with a simulated HA frontend."""

from pathlib import Path
from shutil import which

import pytest
from playwright.sync_api import expect, sync_playwright


@pytest.fixture
def page():
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(executable_path=which("chromium"))
        page = browser.new_page()
        page.set_default_timeout(9000)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        resource = Path(__file__).resolve().parents[1] / "esp-remote-desktop.js"
        page.add_script_tag(path=str(resource), type="module")
        page.evaluate("""async () => {
          await customElements.whenDefined("esp-remote-desktop");
          window.card = document.createElement("esp-remote-desktop");
          document.body.append(card);
        }""")
        yield page
        browser.close()
        assert not errors


# Adapted from esphome-intercom/tests/test_remote_screen_browser.py (MIT).
@pytest.fixture
def remote(page):
    page.evaluate("""() => {
      window.sent = [];
      window.framesRead = 0;
      const services = {};
      for (const k of ["touch", "swipe", "take_screenshot", "take_screenshot_if_changed"])
        services["desk_" + k] = {};
      window.device = {language:"en", devices:{esp:{name:"desk"}}, entities:{}, states:{},
        services:{esphome:services}, async callService(domain, name, args) {
          sent.push([domain, name, args]);
          if (name === "desk_take_screenshot") {
            device.states["sensor.desk_screenshot_id"].state = "two";
            card.hass = device;
          }
        }, async fetchWithAuth(path, options) {
          if (!path.startsWith("/api/image_proxy/image.screen?capture=") || options.cache !== "no-store")
            throw Error("Unexpected request");
          framesRead++;
          return new Response('<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="800"></svg>',
            {headers:{"Content-Type":"image/svg+xml"}});
        }};
      for (const [k,v] of Object.entries({"sensor.desk_screenshot_id":"one","sensor.desk_screenshot_status":"Ready",
          "light.desk_display_backlight":"on","image.screen":"image"})) {
        device.entities[k]={device_id:"esp"}; device.states[k]={state:v};
      }
      card.style.cssText="display:block;width:320px;height:520px";
      card.setConfig({device_id:"esp"});
      card.hass=device;
    }""")
    return page.locator("esp-remote-desktop")


def test_gestures_visibility_and_live_capture(page, remote):
    img = remote.locator("img")
    remote.get_by_role("button", name="Refresh now").click()
    page.wait_for_function("card.screen.frame==='two' && !card.screen.busy && !card.screen.loading")
    assert page.evaluate("sent.map(s=>s[1])") == ["turn_on", "desk_take_screenshot"]
    rect = img.bounding_box()
    x, y = rect["x"] + rect["width"]/2, rect["y"] + rect["height"]/2
    page.mouse.click(x, rect["y"] + 4)
    assert page.evaluate("sent.length") == 2
    page.mouse.click(x, y)
    page.wait_for_function("sent.length>=4")
    tap = page.evaluate("sent[2]")
    assert tap[1] == "desk_touch"
    assert abs(tap[2]["x"] - 640) <= 1 and abs(tap[2]["y"] - 400) <= 1
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x+rect["width"]/4, y)
    page.mouse.up()
    page.wait_for_function("sent.length>=6")
    swipe = page.evaluate("sent[4]")
    assert swipe[1] == "desk_swipe" and abs(swipe[2]["x2"] - 960) <= 1
    remote.get_by_role("button", name="Enlarge").click()
    expect(remote.get_by_role("dialog")).to_be_visible()
    remote.get_by_role("button", name="Close", exact=True).click()
    page.mouse.move(x, y)
    page.mouse.down()
    page.evaluate("device.states['sensor.desk_screenshot_id'].state='three';card.hass=device")
    page.mouse.move(x, rect["y"] + 1)
    page.mouse.up()
    page.wait_for_function("sent.filter(s=>s[1]==='desk_swipe').length===2")
    assert page.evaluate("sent.filter(s=>s[1]==='desk_swipe')[1][2].y2") == 0
    page.wait_for_function("card.screen.frame==='three' && !card.screen.afterInput")
    baseline = page.evaluate("framesRead")
    remote.get_by_role("button", name="Live off").click()
    page.wait_for_function("sent.filter(s=>s[1]==='desk_take_screenshot_if_changed').length>=4")
    expect(remote.get_by_role("button", name="Live on")).to_be_visible()
    expect(remote.get_by_role("button", name="Refresh now")).to_be_hidden()
    assert page.evaluate("framesRead") <= baseline + 1
    page.evaluate("card.remove()")
    count = page.evaluate("sent.length")
    page.wait_for_timeout(1200)
    assert page.evaluate("sent.length") == count


def test_unlinked_image_manual_overrides_and_conflicts(page, remote):
    refresh = remote.locator(".capture")
    page.evaluate("""() => {
      device.entities["image.screen"].device_id = null;
      device.entities["image.unrelated"] = {device_id:"other"};
      card.setConfig({entity:"image.screen"});
    }""")
    expect(refresh).to_be_disabled()
    page.evaluate("""() => {
      device.devices.esp.name = "Friendly name";
      device.entities["sensor.renamed"] = {device_id:"esp"};
      device.states["sensor.renamed"] = {state:"new"};
      card.setConfig({remote_image:"image.screen",remote_capture_id:"sensor.renamed",
        remote_service:"desk"});
    }""")
    expect(refresh).to_be_enabled()
    page.wait_for_function("card.screen.frame==='new'")
    for override in [
        {"entity": "image.unrelated"},
        {"remote_capture_id": "sensor.other_screenshot_id"},
        {"remote_service": "other"},
        {"remote_backlight": "light.other_display_backlight"},
    ]:
        page.evaluate("""override => {
          device.entities["sensor.other_screenshot_id"] = {device_id:"other"};
          device.entities["light.other_display_backlight"] = {device_id:"other"};
          device.services.esphome.other_take_screenshot = {};
          card.setConfig({device_id:"esp", entity:"image.screen", ...override});
        }""", override)
        expect(refresh).to_be_disabled()
    assert page.evaluate("sent") == []


def test_reconfigure_and_reconnect(page, remote):
    page.evaluate("""() => {
      card.setConfig({entity:"image.screen",name:"<b>Desk</b>"});
      card.hass = {...device, language:"it"};
    }""")
    expect(remote.locator("strong")).to_have_text("<b>Desk</b>")
    remote.get_by_role("button", name="Aggiorna ora").click()
    page.evaluate("""() => {
      card.remove();
      document.body.append(card);
    }""")
    page.wait_for_function("card.screen.frame==='one'")
    page.wait_for_timeout(300)
    assert page.evaluate("sent.map(s=>s[1])") == ["turn_on"]
    assert page.evaluate("card.screen.dead") is False


def test_visual_editor_preserves_options_and_clears_old_bindings(page):
    result = page.evaluate("""() => {
      const editor = card.constructor.getConfigElement();
      editor.hass = {language:"it"};
      editor.setConfig({type:"custom:esp-remote-desktop",name:"Desk",device_id:"a",
        remote_image:"image.screen",remote_service:"desk"});
      const form = editor.shadowRoot.querySelector("ha-form");
      let saved;
      editor.addEventListener("config-changed", e => saved = e.detail.config);
      form.dispatchEvent(new CustomEvent("value-changed",
        {detail:{value:{...form.data,device_id:"b"}}}));
      return [saved, form.computeLabel({name:"device_id"})];
    }""")
    assert result == [
        {"type": "custom:esp-remote-desktop", "name": "Desk", "device_id": "b"},
        "Dispositivo",
    ]


def test_offline_cancels_pending_capture(page, remote):
    remote.locator(".capture").click()
    page.evaluate("""() => {
      device.states["sensor.desk_screenshot_id"].state = "unavailable";
      card.hass = device;
    }""")
    page.wait_for_function("!card.screen.busy")
    expect(remote.locator(".capture")).to_be_disabled()
    expect(remote.locator(".live")).to_be_disabled()
    expect(remote.locator("img")).to_be_hidden()
    assert page.evaluate("sent.map(s=>s[1])") == ["turn_on"]


def test_half_resolution_uses_full_touch_surface_for_taps_and_swipes(page, remote):
    page.evaluate("""() => {
      device = {...device};
      device.entities = {...device.entities,
        "sensor.desk_screenshot_scale": {device_id:"esp"},
        "sensor.other_screenshot_scale": {device_id:"other"}};
      device.states["sensor.desk_screenshot_scale"] = {state:"2"};
      device.states["sensor.other_screenshot_scale"] = {state:"1"};
      const fetch = device.fetchWithAuth;
      device.fetchWithAuth = async (...args) => new Response((await (await fetch(...args)).text())
        .replace("1280", "640").replace("800", "400"), {headers:{"Content-Type":"image/svg+xml"}});
      card.hass = {...device};
    }""")
    page.wait_for_function("card.screen.img.naturalWidth===640 && card.screen.frame==='one'")
    rect = remote.locator("img").bounding_box()
    x, y = rect["x"] + rect["width"]/2, rect["y"] + rect["height"]/2
    page.mouse.click(x, y)
    tap = page.evaluate("sent[0]")
    assert tap[1] == "desk_touch"
    assert abs(tap[2]["x"] - 640) <= 1 and abs(tap[2]["y"] - 400) <= 1
    page.wait_for_function("!card.screen.sending")
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(rect["x"] + rect["width"] + 5, rect["y"] + rect["height"] - 1)
    page.mouse.up()
    swipe = page.evaluate("sent.find(s=>s[1]==='desk_swipe')[2]")
    assert abs(swipe["x1"] - 640) <= 1 and abs(swipe["y1"] - 400) <= 1
    assert (swipe["x2"], swipe["y2"]) == (1279, 799)


def test_scale_must_be_known_and_stable_during_input(page, remote):
    page.evaluate("""() => {
      device = {...device};
      device.entities = {...device.entities, "sensor.desk_screenshot_scale": {device_id:"esp"}};
      card.hass = {...device};
    }""")
    page.wait_for_function("card.screen.frame==='one'")
    rect = remote.locator("img").bounding_box()
    x, y = rect["x"] + rect["width"]/2, rect["y"] + rect["height"]/2
    for value in (None, "unknown", "unavailable", "3", "0"):
        if value is not None:
            page.evaluate("v => {device.states['sensor.desk_screenshot_scale']={state:v}; card.hass=device}", value)
        page.mouse.click(x, y)
        assert page.evaluate("sent") == []
    page.evaluate("""() => {
      device.states["sensor.desk_screenshot_scale"].state="2";
      card.hass={...device, entities:{...device.entities, "sensor.second_screenshot_scale":{device_id:"esp"}}};
    }""")
    page.wait_for_function("card.screen.frame==='one'")
    page.mouse.click(x, y)
    assert page.evaluate("sent") == []
    page.evaluate("card.hass=device")
    page.wait_for_function("card.screen.frame==='one'")
    page.mouse.down()
    page.evaluate("device.states['sensor.desk_screenshot_scale'].state='1'; card.hass=device")
    page.mouse.up()
    assert page.evaluate("sent") == []
    page.mouse.down()
    page.evaluate("device.states['sensor.desk_screenshot_scale'].state='unknown'; card.hass=device")
    page.evaluate("device.states['sensor.desk_screenshot_scale'].state='1'; card.hass=device")
    page.mouse.up()
    assert page.evaluate("sent") == []
    page.mouse.click(x, y)
    assert page.evaluate("sent[0][1]") == "desk_touch"
    assert abs(page.evaluate("sent[0][2].x") - 640) <= 1
