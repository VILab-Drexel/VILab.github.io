# Lab Location Map

The Contact page embeds a Google map in an `<iframe>`. It needs no API key and no billing account.

To move the map, edit `latitude`, `longitude` and `zoom` under `contact.map` in `info.json`:

```json
"contact": {
  "map": {
    "latitude": 39.95683,
    "longitude": -75.19508,
    "zoom": 18
  }
}
```

To find coordinates, right-click a place in Google Maps and click the coordinates to copy them.
