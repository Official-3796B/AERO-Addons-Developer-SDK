/*AERO_RIG_CODEGEN_V1
{
  "schema": 1,
  "feature_id": "number-window-demo",
  "version": "0.1.0",
  "fields": [
    {
      "key": "threshold",
      "kind": "number",
      "label": "Minimum reading (demo units)",
      "default": 2.0
    },
    {
      "key": "enabled",
      "kind": "bool",
      "label": "Enable threshold check",
      "default": true
    }
  ],
  "objects": [
    {
      "name": "window",
      "type": "pluslib_extensions::feature_number_window_demo::Window",
      "args": [
        {
          "field": "threshold"
        }
      ]
    }
  ],
  "initialize": [
    {
      "object": "window",
      "method": "setEnabled",
      "args": [
        {
          "field": "enabled"
        }
      ]
    }
  ]
}
*/
