extends Node2D
## Godot 4. Add as a child to an authorized test scene and call begin_capture().
@export var sample_ui := false
@export_range(1, 10000) var frames := 120
@export_range(0, 10000) var warmup := 30
@export var device := "test-machine"
@export var build := "sample-1"
@export var scene := "circle"
@export var route := "sine"
@export var quality := "gl_compatibility"

var record: Dictionary = {}
var active := false
var measured := true
var previous_us := 0
var index := 0
var deadline := 0
var message := "Enter: profile / B: baseline / Escape: stop"

func begin_capture(profile := true) -> void:
    if active or frames < 1 or frames > 10000 or warmup < 0 or warmup > 10000:
        return
    measured = profile
    record = {"schema": 1, "platform": "godot", "version": Engine.get_version_info()["string"],
        "device": device, "build": build, "scene": scene, "route": route,
        "quality": quality + " " + str(get_viewport_rect().size),
        "variant": "on" if profile else "off",
        "warmup": warmup, "complete": false, "samples": []}
    index = -warmup
    previous_us = Time.get_ticks_usec()
    deadline = previous_us + 60000000
    message = "Recording..."
    active = true

func _unhandled_key_input(event: InputEvent) -> void:
    if not sample_ui or not (event is InputEventKey) or not event.pressed or event.echo:
        return
    match event.keycode:
        KEY_ENTER: begin_capture()
        KEY_B: begin_capture(false)
        KEY_ESCAPE: stop_capture()

func _read_monitor(metric: String, value: float) -> void:
    var item := {"frame": index, "metric": metric, "status": "unavailable", "unit": "s"}
    if value > 0 and is_finite(value):
        item["status"] = "ok"
        item["value"] = value
    record["samples"].append(item)

func _process(_delta: float) -> void:
    if not active:
        return
    var now := Time.get_ticks_usec()
    if now >= deadline:
        stop_capture("timeout")
        return
    index += 1
    if index > 0:
        record["samples"].append({"frame": index, "metric": "frame_interval",
            "unit": "us", "status": "ok", "value": now - previous_us})
        if measured:
            _read_monitor("process", Performance.get_monitor(Performance.TIME_PROCESS))
            _read_monitor("physics", Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS))
    previous_us = now
    if sample_ui:
        queue_redraw()
    if index >= frames:
        stop_capture("finished")

func stop_capture(reason := "cancelled") -> void:
    if not active:
        return
    active = false
    record["complete"] = reason == "finished" and index == frames
    record["reason"] = reason
    var path := "user://capture-%d-%d.json" % [int(Time.get_unix_time_from_system()), Time.get_ticks_usec()]
    if FileAccess.file_exists(path):
        push_error("Existing capture " + path)
        return
    var file := FileAccess.open(path, FileAccess.WRITE)
    if file == null:
        push_error("Cannot write " + path)
        return
    file.store_string(JSON.stringify(record, "", true, true))
    file.flush()
    var error := file.get_error()
    file.close()
    message = reason + " " + ProjectSettings.globalize_path(path)
    if error != OK:
        message = "Write failed " + path
        push_error(message)
    print(message)
    if sample_ui:
        queue_redraw()

func _exit_tree() -> void:
    stop_capture("scene exited")

func _draw() -> void:
    if sample_ui:
        draw_circle(Vector2(250 + 140 * sin(index * 0.08), 170), 40, Color.TEAL)
        draw_string(ThemeDB.fallback_font, Vector2(16, 36), message)
