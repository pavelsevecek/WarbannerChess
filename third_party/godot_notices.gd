extends SceneTree
## Write the engine and library notices from the Godot version used for export.

func _initialize() -> void:
	var lines := PackedStringArray([
		"Godot Engine "+Engine.get_version_info().string,
		Engine.get_license_text(),
		"Third-party components",
	])
	for component in Engine.get_copyright_info():
		lines.append("\n"+component.name)
		for part in component.parts:
			lines.append("Files: "+", ".join(part.files))
			lines.append("Copyright: "+"\n           ".join(part.copyright))
			lines.append("License: "+part.license)

	var licenses := Engine.get_license_info()
	for name in licenses:
		lines.append("\n"+name)
		lines.append(licenses[name])

	var file := FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
	if not file or not file.store_string("\n".join(lines)+"\n"):
		printerr("Could not write Godot license notices.")
		quit(1)
		return
	quit()
