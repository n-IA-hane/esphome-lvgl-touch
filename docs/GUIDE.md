# ESP Remote Desktop guide

Start with the [installation walkthrough](../README.md#quick-start). For input alone, include [touch.yaml](../packages/touch.yaml) and use the native actions below. The package registers an LVGL pointer. It needs no physical touch controller.

## Try a remote phone

![A Home Assistant user follows an animated assistant, swipes and holds a contact on a round ESP32 screen.](images/ws3-guide.png)

On a compatible VoIP Stack round display, switch **Live** on. Drag from the
lower half of the assistant screen toward the top to open Contacts. Hold
a favorite with several visible routes, then release to see the choices.
The star marks the default route. A short tap on another row, including its
handset icon, calls that destination. To leave without calling, use the back
arrow. Swipe down from the top of the list to return to the assistant.

The illustration shows a round screen. The card displays the full rectangular
image buffer. Other ESPHome projects follow their own navigation and gestures.

## Direct actions

With the [S3 example](../examples/lvgl-s3.yaml) installed and connected, open **Developer tools > Actions** and try the center switch.

```yaml
action: esphome.touch_lvgl_s3_touch
data: {x: 120, y: 120}
```

A short press lasts about 80 ms. For a swipe, choose two points inside the active display. This example scrolls upward on a screen with a scrollable list.

```yaml
action: esphome.touch_lvgl_s3_swipe
data:
  x1: 120
  y1: 186
  x2: 120
  y2: 55
  duration_ms: 320
```

For a hold, keep both endpoints identical. On the [360 × 360 Studio lights panel](../examples/studio-lights.yaml), this triggers night mode. Change the action prefix to match your device.

```yaml
action: esphome.studio_swipe
data: {x1: 180, y1: 313, x2: 180, y2: 313, duration_ms: 900}
```

Both axes start at zero in the upper left. The firmware accepts 80 to 2000 ms. It rejects out-of-range points, overlapping input and touches during screen transitions. A physical touch or screen change can cancel a gesture. A successful Home Assistant action means the request was sent. Check the visible result before retrying.

## Use the demo controls

Start with an ESPHome configuration for your board, display and LVGL instance. On a square 360 × 360 display, merge the demo package into the same `packages` block as the two packages from [Quick start](../README.md#quick-start).

```yaml
packages:
  studio: github://n-IA-hane/esphome-lvgl-touch/examples/studio-lights.yaml@dev
```

Use a blank LVGL screen for this example. If your configuration already defines pages, put the demo widgets in a page instead of merging root widgets. The lamp changes only the display. Its button is near (180, 119), the slider runs from (54, 252) to (306, 252), and the night preset button is near (180, 313).

For a small round GC9A01A, use the separate [S3 example](../examples/lvgl-s3.yaml) with its center switch. Clone the repository to keep the relative includes together. Adapt its display wiring, backlight control, network and PSRAM settings to your board. The checked-in network strings are examples. Use your own local secrets.

## Card options

| YAML key | Meaning |
| --- | --- |
| `type` | `custom:esp-remote-desktop` |
| `device_id` | ESPHome device in the Home Assistant device registry. Choose this first in the visual editor. |
| `entity` | Home Assistant `image.*` for the latest screenshot. The editor accepts an image linked to the ESP or a separate Template Image. |
| `name` | Optional title, defaults to the device name. |
| `remote_capture_id` | The device's capture ID sensor. Set explicitly for renamed sensors. It can identify the ESP when the image helper has no device. |
| `remote_capture_status` | Optional screenshot status sensor. The card detects the standard suffix automatically. |
| `remote_service` | Action prefix only. For `esphome.studio_swipe`, use `studio`. |
| `remote_backlight` | Optional `light.*` on the same ESP. A manual refresh wakes the detected or configured display light. |

The editor clears the previous bindings when you change devices. Automatic selection needs one unambiguous match. If several images belong to an ESP, specify the correct one. With an unlinked image, select the device or its capture ID sensor. The desktop supports one pointer at a time. Dragging sends a bounded path after release. There is no continuous mouse tracking.

### Half-resolution screenshots

The card reads the ESPHome device’s diagnostic sensor ending in
`_screenshot_scale`. A value of `1` uses the full image dimensions. With `2`,
a 640 × 400 screenshot covers a 1280 × 800 display. A tap at the center
sends (640, 400), and a swipe to the lower right ends at (1279, 799).
Use full LVGL coordinates in direct actions as well.

Older firmware without this sensor defaults to full resolution. Keep the
standard suffix when using reduced images. If the sensor is ambiguous,
unavailable or reports another value, the card displays the image and ignores
gestures. Repeat a gesture if the scale changed while pressing.

## Access and privacy

* Enable [ESPHome API encryption](https://esphome.io/components/api/) and grant control only to trusted users. A touch on an automation button can operate equipment.
* Screenshot downloads use a separate HTTP endpoint. The [Template Image example](../examples/home-assistant.yaml) assumes a trusted network where Home Assistant can read it. Keep the ESP off the public Internet. The card accepts an image entity. A Generic Camera entity for authenticated streams cannot be used directly.
* Check the action prefix and image together before the first tap. The card rejects detected device mismatches, but an explicitly supplied action prefix and an unlinked image cannot always be verified automatically.
* Put only the JavaScript module in the [public www folder](https://contributors.home-assistant.io/frontend/custom-ui/resources/). Keep credentials outside it. Screen contents are visible to users who can access the image.
* Live mode requests changed frames while the card is visible. The device still spends CPU time capturing and comparing images. A clock with moving seconds can change every frame. Turn Live off for on-demand use.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Screen unavailable | Confirm that the ESP is online, the screenshot ID sensor is enabled and the action prefix matches Developer tools. |
| Refresh works, Live is missing | Install the [Screenshot dev package](https://github.com/n-IA-hane/esphome-screenshot/blob/dev/packages/screenshot.yaml) with `take_screenshot_if_changed`. |
| Image appears, touch is unavailable | Check that the touch package was compiled and that both actions are registered on the same node. |
| Black or old image | Press Take screenshot on the device page. Verify the status, helper URL, hostname, JPEG buffer size and capture ID. Check that the screen is awake. |
| Touch lands in the wrong place | Use the complete, uncropped LVGL screen. Keep the screenshot component's additional JPEG rotation at zero. Set the physical panel rotation in its display configuration. |
| Screen changed. Tap again. | A frame changed during the gesture or the still image was old. Check the refreshed image before tapping. |
| Custom element missing | Verify the module URL, reload the browser and update the resource query string if it is cached. |

## Development

Use Python 3.14, Node.js, CMake and a C++17 compiler. From the repository root, run

```sh
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
node --input-type=module --check < esp-remote-desktop.js
python -m pytest -q -m 'not diagnostic_reference'
python -m esphome compile examples/lvgl-s3.yaml
export LVGL_HOST_SOURCE="$PWD/examples/.esphome/build/touch-lvgl-s3/managed_components/lvgl__lvgl"
python -m pytest -q -m diagnostic_reference
```

The first suite checks the browser and generated configuration. The second uses the real LVGL sources and ESP-IDF compile database from the build. It checks rotation, bounds, busy input, scrolling, cancellation and release. These tests run without touching a physical device.
