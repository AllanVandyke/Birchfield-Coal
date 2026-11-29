def blends_list():
		
	# These lists need to be in the same order as shwon in the 'Select New Blend' dropdown on the 'Edit Blends' popup
	# Blend = [Blend Name, Product 1, Product 1 %, Product 2, Product 2 %]
		
	Blend01 = ['Blend 01', 'Giles Peas', 60, 'Strongman Peas', 40]  # 0
	Blend02 = ['Blend 02', 'Giles Peas', 70, 'Strongman Peas', 30]  # 1
	Blend03 = ['Blend 03', 'Giles Nuts', 50, 'Strongman Nuts', 50]  # 2
	Blend04 = ['Blend 04', 'Giles Chip', 55, 'Strongman Chip', 45]  # 3
	Blend05 = ['Blend 05', 'Giles Chip', 60, 'Strongman Chip', 40]  # 4
	Blend06 = ['Blend 06', 'WMG', 70, 'Strongman Peas', 30]         # 5
	Blend07 = ['Blend 07', 'Heaphy Chip', 75, 'Strongman Chip', 25] # 6
	Blend09 = ['Blend 09', 'Heaphy Peas', 75, 'Strongman Peas', 25] # 7
	Blend11 = ['Blend 11', 'Strongman Peas', 75, 'Giles Peas', 25]  # 8
	Blend12 = ['Blend 12', 'Strongman Peas', 70, 'Giles Peas', 30]  # 9
	Blend13 = ['Blend 13', 'Strongman Peas', 60, 'Giles Peas', 40]  # 10
	Blend14 = ['Blend 14', 'Strongman Peas', 50, 'Giles Peas', 50]  # 11
	Blend31 = ['Blend 31', 'Strongman Chip', 55, 'Giles Chip', 45]  # 12
	Blend32 = ['Blend 32', 'Strongman Chip', 50, 'Giles Chip', 50]  # 13
	Blend33 = ['Blend 33', 'Strongman Chip', 50, 'Giles Peas', 50]  # 14
	Blend37 = ['Blend 37', 'Giles Nuts', 70, 'StrongMan Nuts', 30]  # 15
	Blend38 = ['Blend 38', 'Strongman Nuts', 60, 'Giles Nuts', 40]  # 16
	Blend39 = ['Blend 39', 'Giles Nuts', 50, 'Strongman Nuts', 25]  # 17
	Blend39_1 = ['Blend 39_1', 'Strongman Chip', 25, '', 0]         # 18
	Blend52 = ['Blend 52', 'Giles Chip', 70, 'Strongman Chip', 30]  # 19
	GilesPeas = ['Giles Peas', 'Giles Peas', 100, '', 0]            # 20
	GilesNuts = ['Giles Nuts', 'Giles Nuts', 100, '', 0]            # 21
	StrongNuts = ['Strongman Nuts', 'Strongman Nuts', 100, '', 0]   # 22
	
	Blends = [Blend01, Blend02, Blend03, Blend04, Blend05, Blend06, Blend07, Blend09, Blend11, Blend12, Blend13, Blend14, Blend31, Blend32, Blend33, Blend37, Blend38, Blend39, Blend39_1, Blend52, GilesPeas, GilesNuts, StrongNuts]
	
	return Blends

def select_blend(parentTagPath, selectedCustomer, newBlendVal, newName):
	logger = system.util.getLogger('allan')
	# logger.info('New Blend Value: %s' %(newBlendVal))
	results = system.tag.browse(parentTagPath, {"recursive": False})
	paths = [str(tag['fullPath']) for tag in results]
	values = system.tag.readBlocking(paths)
	# print(values[-1].value['CUSTOMER'])
	
	Blends = blends_list()
	
	pos = 0
	# pos is used as an enumerator through the list
	
	for item in values:
		if selectedCustomer == item.value['CUSTOMER']:
			path = paths[pos]
			customerPath = path + '/CUSTOMER'
			pathBlend = path + '/BLEND'
			pathProduct1 = path + '/PRODUCT-1'
			pathProduct1Percent = path + '/PRODUCT-1-PERCENT'
			pathProduct2 = path + '/PRODUCT-2'
			pathProduct2Percent = path + '/PRODUCT-2-PERCENT'
			pathList = [pathBlend, pathProduct1, pathProduct1Percent, pathProduct2, pathProduct2Percent]
			if newName != '' and newName != selectedCustomer:
				system.tag.writeBlocking([customerPath], [newName])
			if newBlendVal !='':
				valueList = Blends[newBlendVal]
				system.tag.writeBlocking(pathList, valueList)
			break
		pos += 1
	
	
	
	
	
	