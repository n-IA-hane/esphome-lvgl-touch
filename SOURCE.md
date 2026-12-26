# Source and test provenance

The [original MIT project](https://github.com/n-IA-hane/esphome-intercom/tree/23edddce616565c63ecbfa1f470e4d6557c7753f) supplied the LVGL pointer driver, ESPHome actions, test fixtures and the initial screen viewer. See the [license](LICENSE).

* [Coordinate input](https://github.com/n-IA-hane/esphome-intercom/tree/23edddce616565c63ecbfa1f470e4d6557c7753f/esphome/components/lvgl_touch_diagnostic) retains its component name for existing YAML users.
* [Remote view](https://github.com/n-IA-hane/esphome-intercom/blob/23edddce616565c63ecbfa1f470e4d6557c7753f/custom_components/voip_stack/frontend/voip-stack-remote-screen.js) supplied the viewer and gesture handling. The standalone resource adds its own Lovelace element, editor, translations and device selection.
* [ESPHome Screenshot](https://github.com/n-IA-hane/esphome-screenshot/tree/dev) owns JPEG capture, change detection and HTTP publication.

The demo runs the actual JavaScript card in a Home Assistant browser session. A test adapter forwards its ESPHome actions to the production TapInput driver on desktop LVGL 9.6. A simulated desk lamp responds to LVGL events. The adapter returns JPEGs of the resulting framebuffer. The GIF illustrates interactions with edited timing. It does not measure network latency, encoding throughput or physical hardware performance.
