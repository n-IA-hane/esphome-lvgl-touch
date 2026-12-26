# ESPHome LVGL Touch

![From a PC in the studio, n-IA-hane uses Home Assistant to switch on a lamp on the ESP32 panel in the living room.](docs/images/remote-desktop.png)

**Put your ESPHome touchscreen on a Home Assistant dashboard. Tap a button, drag a slider or hold for a scene.** LVGL handles the gesture on the device, so the controls you already built keep their callbacks.

[ESPHome Screenshot](https://github.com/n-IA-hane/esphome-screenshot/tree/dev) brings the picture back. **ESP Remote Desktop**, the standalone Lovelace card in this repository, puts the two together. You can also use the touch actions directly from an automation. No VoIP Stack installation is required.

[Quick start](#quick-start) · [Install the card](#install-the-card) · [Examples](#examples) · [Troubleshooting](docs/GUIDE.md#troubleshooting) · [Source and tests](SOURCE.md)

## From the assistant to a call

<p align="center">
  <img src="docs/images/ws3-remote.gif" width="430" alt="Turn Live on, watch the assistant, swipe up to Contacts, hold Alex and tap the handset next to Mobile.">
</p>

**Live on → swipe up → hold Alex → tap the handset beside Mobile.**
The assistant frames came from a real Waveshare ESP32-S3 Touch LCD 1.85C V2.
The contact list and call use a [lab simulation](SOURCE.md) with fictional numbers.
On a connected phone the final tap places a call. The card sends gestures.
The ESP's own firmware decides what those gestures do.

## Quick start

Use an ESPHome node with an existing LVGL screen. The combined example targets ESP32-S3 with PSRAM and ESP-IDF. The development branches include the change-aware capture action used by Live mode. Pin reviewed commits for repeatable builds.

### Add remote input

If you already have ESPHome Screenshot with its API package, add just the first package below. Otherwise merge both into your node. Keep your existing Wi-Fi, display, LVGL and encrypted API settings.

```yaml
packages:
  remote_touch: github://n-IA-hane/esphome-lvgl-touch/packages/touch.yaml@dev
  screenshot: github://n-IA-hane/esphome-screenshot/packages/screenshot.yaml@dev
```

For a new screenshot setup, also add the following. Replace `lvgl_ui` with your LVGL ID. The 64 KiB JPEG limit is for a small panel. See [buffer sizing and compatible display drivers](https://github.com/n-IA-hane/esphome-screenshot/tree/dev) for larger screens.

```yaml
external_components:
  - source: github://n-IA-hane/esphome-screenshot@dev
    components: [esp_screenshot]

esp_screenshot:
  id: screen_capture
  lvgl_id: lvgl_ui
  path: screen
  quality: 85
  max_jpeg_size: 65536
  capture_id:
    name: Screenshot ID
  capture_status:
    name: Screenshot status
```

Compile and install the firmware. Connect the node to Home Assistant through the ESPHome integration. Press **Take screenshot** once. Check that the ID changes and the status reads **Ready**.

### Show the screen in Home Assistant

For the example node `touch-lvgl-s3`, create a **Template Image** helper named **Studio screen**. Go to **Settings > Devices & services > Helpers > Create helper > Template > Image**. Set the URL to

```jinja
http://touch-lvgl-s3.local/esp_screenshot/screen/image.jpg?capture={{ states('sensor.touch_lvgl_s3_screenshot_id') }}
```

Use the hostname Home Assistant can reach and your actual sensor ID. The capture ID changes the URL when the picture changes. The [YAML equivalent](examples/home-assistant.yaml) includes an availability template. Use one method.

### Install the card

1. Download [esp-remote-desktop.js](https://raw.githubusercontent.com/n-IA-hane/esphome-lvgl-touch/dev/esp-remote-desktop.js) to `/config/www/esp-remote-desktop.js`. If you just created `www`, restart Home Assistant to serve it.
2. In [Settings > Dashboards > Resources](https://contributors.home-assistant.io/frontend/custom-ui/resources/) add `/local/esp-remote-desktop.js` as a **JavaScript module**. The Resources menu may require Advanced Mode in your profile. Reload the dashboard.
3. Edit your dashboard and choose **Add card > ESP Remote Desktop**. Pick the ESPHome device first, then its screenshot image. Or use a Manual card with the [example YAML](examples/dashboard.yaml).

```yaml
type: custom:esp-remote-desktop
name: Studio
entity: image.studio_screen
remote_capture_id: sensor.touch_lvgl_s3_screenshot_id
remote_capture_status: sensor.touch_lvgl_s3_screenshot_status
remote_service: touch_lvgl_s3
```

Check the ESPHome action names in **Developer tools > Actions**. For `esphome.touch_lvgl_s3_touch`, the prefix is `touch_lvgl_s3`. If the image is linked to the device and discovery is unambiguous, try just `type` and `entity`. [All card options](docs/GUIDE.md#card-options).

### Try a gesture

Choose **Refresh now** to see a single frame. **Live off** and **Live on** show the current state. Tap that control to switch modes. Use the expand icon for small targets.

<p align="center">
  <img src="docs/images/remote-desktop.gif" width="430" alt="ESP Remote Desktop turns the lamp on, drags it to 83 percent, then holds Night mode to dim it to 8 percent.">
</p>

*The card and the LVGL pointer driver are real. This [desktop demo](SOURCE.md) uses a simulated lamp and a test transport. Timing is edited.*

| Tap the power button | Hold for night mode |
| --- | --- |
| ![Lamp on at 32 percent](docs/images/lamp-on.png) | ![Lamp dimmed to 8 percent](docs/images/night-mode.png) |

A gesture is sent when you release. A tap uses the current logical pixel coordinates. Dragging sends a straight swipe. Holding still for at least half a second sends a stationary press. LVGL decides what each widget does.

Live mode asks the ESP for changes roughly once a second, or every two seconds on large displays. The ESP still renders and encodes each requested capture. An identical JPEG keeps its ID, so the card does not fetch another copy. Live mode stops after a minute without interaction or when you leave the view. Neither component creates a screenshot archive.

**Enable this only on trusted devices and networks.** The card can operate real controls. Protect the native API and the screenshot endpoint separately. [Read the access notes](docs/GUIDE.md#access-and-privacy) before connecting a sensitive screen.

## Examples

| File | What to try |
| --- | --- |
| [ESP32-S3 with GC9A01A](examples/lvgl-s3.yaml) | Compile from a clone. Adapt the pins, Wi-Fi and API encryption before flashing. Tap the switch at (120, 120). |
| [Studio lights](examples/studio-lights.yaml) | Try the lamp, slider and night mode from the demo on a 360 × 360 LVGL screen. |
| [Home Assistant image](examples/home-assistant.yaml) | Fetch the current JPEG using the capture ID. |
| [Dashboard card](examples/dashboard.yaml) | Connect the viewer and the touch actions. |
| [Tap, swipe and hold](docs/GUIDE.md#direct-actions) | Use coordinates from an automation, even without the card. |

## Development

[Build and test instructions](docs/GUIDE.md#development) cover Chromium, ESPHome code generation, the firmware build and the LVGL input tests. See [the pointer driver](esphome/components/lvgl_touch_diagnostic/README.md) for cancellation, timing and memory details.

Developed by [n-IA-hane](https://github.com/n-IA-hane). [MIT license](LICENSE) · [Sponsor the project](https://github.com/sponsors/n-IA-hane)
