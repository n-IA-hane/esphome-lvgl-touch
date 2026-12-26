# Source and test provenance

The [original MIT project](https://github.com/n-IA-hane/esphome-intercom/tree/23edddce616565c63ecbfa1f470e4d6557c7753f) supplied the LVGL pointer driver, ESPHome actions, test fixtures and the initial screen viewer. See the [license](LICENSE).

* [Coordinate input](https://github.com/n-IA-hane/esphome-intercom/tree/23edddce616565c63ecbfa1f470e4d6557c7753f/esphome/components/lvgl_touch_diagnostic) retains its component name for existing YAML users.
* [Remote view](https://github.com/n-IA-hane/esphome-intercom/blob/23edddce616565c63ecbfa1f470e4d6557c7753f/custom_components/voip_stack/frontend/voip-stack-remote-screen.js) supplied the viewer and gesture handling. The standalone resource adds its own Lovelace element, editor, translations and device selection.
* [ESPHome Screenshot](https://github.com/n-IA-hane/esphome-screenshot/tree/dev) owns JPEG capture, change detection and HTTP publication.

## Studio lamp

The demo runs the actual JavaScript card in a Home Assistant browser session. A test adapter forwards its ESPHome actions to the production TapInput driver on desktop LVGL 9.6. A simulated desk lamp responds to LVGL events. The adapter returns JPEGs of the resulting framebuffer. The GIF illustrates interactions with edited timing. It does not measure network latency, encoding throughput or physical hardware performance.

## WS3 phone

The assistant sequence uses JPEG frames collected with the standalone card
in Live mode on a Waveshare ESP32-S3 Touch LCD 1.85C V2. The demo replays
them with edited timing. The phone list uses the ESPHome LVGL host renderer
with fictional contacts. A test adapter receives the card's swipe, stationary
hold and short tap, then shows the corresponding demonstration screen.
The last frame simulates dialing. No call leaves the demo.
