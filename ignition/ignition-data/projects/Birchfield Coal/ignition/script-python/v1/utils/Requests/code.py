
base_URL = "http://flask-api:5000/"  # port 5000 is the internal container port. Use this, not the exposed port
get_All =  base_URL + "collection"
single = base_URL + "blend"
client = system.net.httpClient()


def get_root():
	response = client.get(base_URL) 
	if response.good:
		data = response.getJson()
		return data
	else:
		return {"message": "Database not found"}
			
def get_all_blends():
	response = client.get(get_All) 
	if response.good:
		data = response.getJson()
		return data
	else:
		return {"message": "Database not found"}
		
def get_single_blend(oid):
	response = client.get(single + "/" + oid) 
	if response.good:
		data = response.getJson()
		return data
	else:
		return {"message": "Database not found"}
		
def create_blend(customer, blend, prod_1, prod_2, prod_1_percent, prod_2_percent):
	payload = {
		"CUSTOMER": customer,
		"BLEND": blend,
		"PRODUCT-1": prod_1,
		"PRODUCT-2": prod_2,
		"PRODUCT-1-PERCENTAGE": prod_1_percent,
		"PRODUCT-2-PERCENTAGE": prod_2_percent
	}
	response = client.post(single, data=payload)
	return response
	
def Update_blend(customer, blend, prod_1, prod_2, prod_1_percent, prod_2_percent, oid):
	path = single + '/' + oid
	payload = {
		"CUSTOMER": customer,
		"BLEND": blend,
		"PRODUCT-1": prod_1,
		"PRODUCT-2": prod_2,
		"PRODUCT-1-PERCENTAGE": prod_1_percent,
		"PRODUCT-2-PERCENTAGE": prod_2_percent
	}
	response = client.patch(path, data=payload)
	return response
	
def delete_blend(oid):
	path = single + "/" + oid
	response = client.request(path, method="DELETE")
	return response
    	