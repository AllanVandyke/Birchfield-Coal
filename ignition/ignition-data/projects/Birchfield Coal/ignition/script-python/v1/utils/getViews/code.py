def OpenPopup(role, roles, tagPath, popupID):
	logger = system.util.getLogger('allan')
	
	project = system.perspective.getProjectInfo()  # retrieve all project details
	views = project['views']                       # view from project details
	# popupFolder = "prolec-global-v1/Popups/"
	
	boiler1ViewPath = "Boiler/Views/Boiler1"
	boiler2ViewPath = "Boiler/Views/Boiler2"
	
	
	pathLength = len(popupFolder)
	popupNames = []
	
	# logger.info(str(views[10]["path"]))
	
	for item in views:
		# logger.info(str(item["path"]))
		index = item["path"].find(popupFolder)
		if index != -1:
			popupNames.append(item["path"][pathLength:])
	
	# logger.info(str(popupNames))
	
	last = tagPath.rfind("/")              # find the last /
	parentTagPath = tagPath[slice(last)]   
	#  This will result in the parent path because the slice removes everything from the last /
	
	
	config = system.tag.getConfiguration(parentTagPath, False)
	# The starting point where the tags and details will be retrieved. 
	# False means no recursive. It doesn't look in sub folders
	
	for item in config:
		popupType = item['parameters']['popupTemplate'].value
		# This retrieves the string value from ['parameters']['popupTemplate']
		
	popupTemplate = "prolec-global-v1/Popups/" + popupType
	# append the string value to the path

	