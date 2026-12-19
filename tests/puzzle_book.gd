extends SceneTree

const PuzzleBook = preload("res://game/puzzle_book.gd")
const SaveFile = preload("res://game/save_file.gd")
var path := "user://puzzle-book-test-%d.json" % OS.get_process_id()
var failures := 0


func verify(condition: bool, label: String) -> void:
	if not condition:
		failures += 1
		printerr("FAILED ",label)


func test_library() -> void:
	var book := PuzzleBook.new("")
	var results := {}
	for i in book.count:
		var row := book.pick()
		results[row[0]] = true
	verify(book.count==10000 and results.size()==10000,"draw every Lichess puzzle once")
	for level in range(1,6):
		book.filter_by(level,"")
		verify(book.count==2000,"balanced "+PuzzleBook.LEVELS[level]+" pool")
	for tag in PuzzleBook.THEMES:
		book.filter_by(0,tag)
		verify(book.count>0 and (tag=="" or tag in book.pick()[4].split(" ")),"available theme "+tag)
		book.filter_by(PuzzleBook.ADAPTIVE,tag)
		var seen := {}
		for i in 10:
			var row := book.pick()
			verify(absi(int(row[3])-book.rating)<=100 and (tag=="" or tag in row[4].split(" "))
				and not seen.has(row[0]),"nearby adaptive puzzle for "+tag)
			seen[row[0]] = true
	verify(SaveFile.write(path,{"version":1, "rating":2100, "best":12, "streak":8,
		"results":results}),"write a complete puzzle history")
	book = PuzzleBook.new(path)
	verify(book.solved==10000 and book.streak==8 and book.is_solved(book.pick()[0]),
		"all completions fit in the save and remain playable")
	book.filter_by(PuzzleBook.ADAPTIVE,"")
	verify(absi(int(book.pick()[3])-2100)<=100,"adaptive practice uses the saved rating")
	DirAccess.remove_absolute(path)


func test_filters() -> void:
	var book := PuzzleBook.new("")
	var daily := book.daily()
	verify(book.count==9 and not daily.is_empty(),"start with all puzzles")
	for level in range(1,6):
		book.filter_by(level,"")
		verify(book.count==[0,1,3,2,2,1][level],"rating boundaries for "+PuzzleBook.LEVELS[level])
	book.filter_by(2,"fork")
	verify(book.count==2,"combine difficulty and exact theme")
	var previous := ""
	for i in 6:
		var row := book.pick()
		verify(row[0] in ["b","c"] and row[0]!=previous,"no repeats across draws or shuffles")
		previous = row[0]
	book.filter_by(5,"mateIn1")
	verify(book.count==0 and book.pick().is_empty(),"empty intersection")
	verify(daily==book.daily(),"daily ignores filters")
	book.filter_by(0,"pin")
	var only := book.pick()
	verify(book.count==1 and only[0]=="e","match complete tag")
	verify(not book.has_next(only) and book.has_next(["other","","",1500,"fork"]),
		"a single result only offers Next from a different puzzle")
	book.record(daily,true)
	verify(not book.save_failed and PuzzleBook.new("").daily()==daily,"stable daily without saving")


func test_adaptive() -> void:
	for win in [true,false]:
		var book := PuzzleBook.new("")
		var daily := book.daily()
		book.filter_by(PuzzleBook.ADAPTIVE,"fork")
		var first := book.pick()
		verify(first[0]=="center","start at the player's rating")
		book.record(first,win)
		verify(book.pick()[0]==("higher" if win else "lower"),"adjust after the rated attempt")
		verify(book.daily()==daily,"daily ignores adaptive selection")
	var sparse := PuzzleBook.new("")
	sparse.rating = 2600
	sparse.filter_by(PuzzleBook.ADAPTIVE,"fork")
	verify(sparse.pick()[0]=="higher","closest fallback respects theme")
	sparse.filter_by(PuzzleBook.ADAPTIVE,"fork")
	verify(sparse.pick()[0]=="center","avoid immediate repeat after refiltering")
	sparse.filter_by(PuzzleBook.ADAPTIVE,"skewer")
	verify(sparse.count==0 and sparse.pick().is_empty(),"empty adaptive theme")


func test_progress(rows: Array) -> void:
	var book := PuzzleBook.new(path)
	verify(book.record(rows[2],true)==16 and book.rating==1216,"equal rating win")
	var saved := PuzzleBook.new(path)
	verify(saved.streak==1 and saved.best==1 and saved.solved==1 and saved.rating==1216,
		"restore first win")
	verify(saved.record(rows[2],false)==0 and saved.record(rows[2],true)==0 and saved.streak==1,
		"replay cannot change rating or streak")
	verify(saved.record(rows[1],false)<0 and saved.streak==0 and saved.best==1,"loss breaks streak")
	var after_loss := saved.rating
	book = PuzzleBook.new(path)
	verify(book.is_rated("b") and not book.is_solved("b") and book.rating==after_loss,
		"failed puzzle remains rated")
	book.filter_by(2,"")
	verify(book.pick()[0]=="d" and book.pick()[0]=="b" and book.pick()[0]=="c",
		"prioritize unrated then missed then solved")
	verify(book.record(rows[1],true)==0 and book.solved==2 and book.streak==0,
		"retry earns completion only")
	saved = PuzzleBook.new(path)
	verify(saved.is_solved("b") and saved.is_solved("c") and saved.solved==2
		and saved.rating==after_loss and saved.best==1 and saved.streak==0,"retry persists")
	var broken := SaveFile.read(path)
	broken.results["unknown"] = true
	broken.results["a"] = "true"
	broken.rating = 10.5
	broken.streak = -4
	broken.best = 12000
	SaveFile.write(path,broken)
	saved = PuzzleBook.new(path)
	verify(saved.solved==2 and not saved.is_rated("a") and not saved.is_rated("unknown")
		and saved.rating==1200 and saved.streak==0 and saved.best==0,"ignore invalid save fields")
	var blocked := PuzzleBook.new(path.path_join("unwritable.json"))
	blocked.record(rows[0],true)
	verify(blocked.save_failed and blocked.solved==1,"keep progress in memory on write failure")


func _initialize() -> void:
	test_library()
	# A small in-memory book makes every draw order and rating boundary testable.
	var source := JSON.new()
	source.data = [
		["a","","",999,"mateIn1"], ["b","","",1000,"fork short"], ["c","","",1200,"mate fork"],
		["d","","",1399,"opening"], ["e","","",1400,"pin"], ["f","","",1799,"endgame"],
		["g","","",1800,"sacrifice"], ["h","","",2199,"skewer"], ["i","","",2200,"mateIn2"],
	]
	source.take_over_path("res://game/puzzles.json")
	test_filters()
	test_progress(source.data)
	source.data = [
		["lower","","",1099,"fork"], ["center","","",1200,"fork"], ["higher","","",1301,"fork"],
		["outside","","",2600,"pin"],
	]
	test_adaptive()
	DirAccess.remove_absolute(path)
	print("Puzzle book: ",failures," failures")
	quit(failures)
