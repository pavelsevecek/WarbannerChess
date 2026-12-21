extends RefCounted
## Shared JSON storage for the match, campaign and player's preferences.

const AUTOSAVE = "autosave.json"
const CAMPAIGN = "campaign.json"
const PUZZLES = "puzzles.json"
const PERSONAL = "personal_puzzles.json"
const SETTINGS = "settings.json"


static func directory() -> String:
	# On Windows the OS data directory is %APPDATA%. Keep engine caches in user://.
	return OS.get_data_dir().path_join("Warbanner Chess") if OS.has_feature("windows") else "user://"


static func prepare_directory(folder: String, legacy: String) -> void:
	if folder==legacy:
		return
	if DirAccess.make_dir_recursive_absolute(folder)!=OK:
		push_warning("Could not create "+folder)
		return
	for name in [AUTOSAVE,SETTINGS]:
		var source := legacy.path_join(name)
		if not FileAccess.file_exists(source):
			continue
		var target := folder.path_join(name)
		# Retire the old path even on a conflict, or clearing the new autosave
		# would bring back an earlier game on the next launch.
		if FileAccess.file_exists(target):
			target = source+".bak"
			while FileAccess.file_exists(target):
				target += ".bak"
		if DirAccess.rename_absolute(source,target)!=OK:
			push_warning("Could not move %s to %s" % [source,target])


static func read(path: String, max_bytes := 256*1024) -> Dictionary:
	if path.is_empty() or not FileAccess.file_exists(path):
		return {}
	var file := FileAccess.open(path,FileAccess.READ)
	if not file or file.get_length()>max_bytes:
		return {}
	var json := JSON.new()
	if json.parse(file.get_as_text())!=OK or not json.data is Dictionary:
		return {}
	return json.data


static func write(path: String, data: Dictionary) -> bool:
	# Finish writing beside the previous save before replacing it.
	var temp := path+".%d.tmp" % OS.get_process_id()
	var file := FileAccess.open(temp,FileAccess.WRITE)
	if not file:
		return false
	var written := file.store_string(JSON.stringify(data))
	file.flush()
	var error := file.get_error()
	file.close()
	if written and error==OK and DirAccess.rename_absolute(temp,path)==OK:
		return true
	DirAccess.remove_absolute(temp)
	return false
