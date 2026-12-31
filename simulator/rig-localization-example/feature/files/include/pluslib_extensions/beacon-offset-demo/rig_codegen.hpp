/*AERO_RIG_CODEGEN_V1
{
  "schema": 1,
  "feature_id": "beacon-offset-demo",
  "version": "0.1.0",
  "requires_config": true,
  "fields": [
    {
      "key": "offsetIn",
      "label": "Beacon X offset (in)",
      "kind": "number",
      "default": 0
    }
  ],
  "objects": [
    {
      "name": "beacon",
      "type": "pluslib_extensions::feature_beacon_offset_demo::Beacon",
      "args": [
        {
          "field": "offsetIn"
        }
      ]
    }
  ],
  "initialize": [],
  "localization_methods": [
    {
      "id": "beacon-offset-demo-snap",
      "label": "Beacon X correction (demo)",
      "mode": "native-only",
      "initialize": [
        {
          "object": "beacon",
          "method": "enable",
          "args": []
        }
      ]
    }
  ]
}
*/
