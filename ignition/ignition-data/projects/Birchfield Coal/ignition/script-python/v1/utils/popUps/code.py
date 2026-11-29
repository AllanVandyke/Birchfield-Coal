def OpenPopup(role, roles, udtTagPath, popupID):
	# udtTagPath needs to be the main UDT path such as [edge]Boiler/Devices/Blower
	logger = system.util.getLogger('allan')
	
	project = system.perspective.getProjectInfo()  # retrieve all project details
	views = project['views']                       # view from project details
	# logger.info(str(views))
	popupFolder = "prolec-global-v1/Popups/"
	pathLength = len(popupFolder)
	popupNames = []
	
	# logger.info(str(views[10]["path"]))
	
	for item in views:
		# logger.info(str(item["path"]))
		index = item["path"].find(popupFolder)
		if index != -1:
			popupNames.append(item["path"][pathLength:])
	
	# logger.info(str(popupNames))
	
	config = system.tag.getConfiguration(udtTagPath, False)
	# The starting point where the tags and details will be retrieved. 
	# False means no recursive. It doesn't look in sub folders
	
	for item in config:
		popupType = item['parameters']['popupTemplate'].value
		# In the UDT parameters, the popup name must be spelt exactly the same as the required popup under "prolec-global-v1/Popups/"
		# This retrieves the string value from ['parameters']['popupTemplate']
		
	popupTemplate = "prolec-global-v1/Popups/" + popupType
	# append the string value to the path

	
	# NOTE: each view where this script is going to be used must have a param for the popupID
	
	if popupType in popupNames:
		if role in roles:
			system.perspective.openPopup(id=popupID, view=popupTemplate, params={
				"tagPath": udtTagPath
			},
			title='',
			draggable=True,
			resizable=False,
			modal=False,
			showCloseIcon=False,)
			
