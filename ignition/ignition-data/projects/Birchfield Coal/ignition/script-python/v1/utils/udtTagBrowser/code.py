class UDTTagBrowser:
    """
    A package for browsing UDT instances and reading specific tag members
    """
    
    def __init__(self):
        self.last_results = []
        self.last_error = None
    
    def browse_udt_tags(self, folder_path, tag_members=None, include_quality=True, include_timestamp=True):
        """
        Browse a folder of UDT instances and read specified tag members from each
        
        Args:
            folder_path (str): Path to folder containing UDT instances (e.g., "[edge]Boiler/Devices")
            tag_members (list): List of tag member names to read (e.g., ["RunHours", "_Description"])
                               If None, defaults to ["RunHours", "_Description"]
            include_quality (bool): Include tag quality in results
            include_timestamp (bool): Include timestamp in results
        
        Returns:
            dict: {
                'success': bool,
                'message': str,
                'device_count': int,
                'devices': [
                    {
                        'device_name': str,
                        'tags': {
                            'tag_name': {
                                'value': any,
                                'path': str,
                                'quality': str (if include_quality),
                                'timestamp': timestamp (if include_timestamp)
                            }
                        }
                    }
                ]
            }
        """
        
        # Set default tag members if none provided
        if tag_members is None:
            tag_members = ["RunHours", "_Description"]
        
        try:
            self.last_error = None
            
            # Validate folder path
            if not folder_path or not isinstance(folder_path, str):
                return self._create_error_result("Invalid folder path provided")
            
            # Browse the folder
            browse_results = system.tag.browse(folder_path)
            
            if not browse_results.results:
                return self._create_error_result("No items found in folder: " + folder_path)
            
            # Find UDT instances and build tag paths
            all_tag_paths = []
            device_info = []
            
            for result in browse_results.results:
                if result.get('hasChildren', False):
                    device_name = result['name']
                    device_tags = []
                    
                    # Build paths for each requested tag member
                    for tag_member in tag_members:
                        tag_path = str(result['fullPath']) + "/" + tag_member
                        all_tag_paths.append(tag_path)
                        device_tags.append({
                            'name': tag_member,
                            'path': tag_path,
                            'index': len(all_tag_paths) - 1
                        })
                    
                    device_info.append({
                        'name': device_name,
                        'tags': device_tags
                    })
            
            if not all_tag_paths:
                return self._create_error_result("No UDT instances found in folder: " + folder_path)
            
            # Read all tags at once for efficiency
            tag_values = system.tag.readBlocking(all_tag_paths)
            
            # Process results
            devices = []
            for device in device_info:
                device_result = {
                    'device_name': device['name'],
                    'tags': {}
                }
                
                # Process each tag for this device
                for tag_info in device['tags']:
                    tag_value = tag_values[tag_info['index']]
                    
                    tag_result = {
                        'value': tag_value.value,
                        'path': tag_info['path']
                    }
                    
                    if include_quality:
                        tag_result['quality'] = str(tag_value.quality)
                    
                    if include_timestamp:
                        tag_result['timestamp'] = tag_value.timestamp
                    
                    device_result['tags'][tag_info['name']] = tag_result
                
                devices.append(device_result)
            
            # Store results for later access
            self.last_results = devices
            
            return {
                'success': True,
                'message': "Successfully read tags from " + str(len(devices)) + " UDT instances",
                'device_count': len(devices),
                'devices': devices
            }
            
        except Exception as e:
            error_msg = "Error browsing UDT tags: " + str(e)
            self.last_error = error_msg
            return self._create_error_result(error_msg)
    
    def browse_udt_tags_nested(self, folder_path, tag_members=None):
        """
        Perform a deeper search for tag members that might be nested within UDT structures
        
        Args:
            folder_path (str): Path to folder containing UDT instances
            tag_members (list): List of tag member names to search for
        
        Returns:
            dict: Same format as browse_udt_tags()
        """
        
        if tag_members is None:
            tag_members = ["RunHours", "_Description"]
        
        try:
            self.last_error = None
            
            browse_results = system.tag.browse(folder_path)
            devices = []
            
            for device_result in browse_results.results:
                if device_result.get('hasChildren', False):
                    device_name = device_result['name']
                    device_tags = {}
                    
                    # Browse inside each UDT instance
                    device_browse = system.tag.browse(str(device_result['fullPath']))
                    
                    # Search for each requested tag member
                    for tag_member in tag_members:
                        tag_found = False
                        
                        # First check direct children
                        for member in device_browse.results:
                            if member['name'] == tag_member:
                                tag_value = system.tag.readBlocking([str(member['fullPath'])])[0]
                                device_tags[tag_member] = {
                                    'value': tag_value.value,
                                    'path': str(member['fullPath']),
                                    'quality': str(tag_value.quality),
                                    'timestamp': tag_value.timestamp
                                }
                                tag_found = True
                                break
                        
                        # If not found, check nested structures
                        if not tag_found:
                            for member in device_browse.results:
                                if member.get('hasChildren', False):
                                    nested_browse = system.tag.browse(str(member['fullPath']))
                                    for nested_member in nested_browse.results:
                                        if nested_member['name'] == tag_member:
                                            tag_value = system.tag.readBlocking([str(nested_member['fullPath'])])[0]
                                            device_tags[tag_member] = {
                                                'value': tag_value.value,
                                                'path': str(nested_member['fullPath']),
                                                'quality': str(tag_value.quality),
                                                'timestamp': tag_value.timestamp
                                            }
                                            tag_found = True
                                            break
                                if tag_found:
                                    break
                    
                    if device_tags:
                        devices.append({
                            'device_name': device_name,
                            'tags': device_tags
                        })
            
            self.last_results = devices
            
            return {
                'success': True,
                'message': "Successfully searched " + str(len(devices)) + " UDT instances (nested search)",
                'device_count': len(devices),
                'devices': devices
            }
            
        except Exception as e:
            error_msg = "Error in nested UDT search: " + str(e)
            self.last_error = error_msg
            return self._create_error_result(error_msg)
    
    def get_devices_summary(self, results=None):
        """
        Get a formatted summary of the browse results
        
        Args:
            results (dict): Browse results (uses last_results if None)
        
        Returns:
            str: Formatted summary string
        """
        
        if results is None:
            if not self.last_results:
                return "No results available"
            devices = self.last_results
        else:
            if not results.get('success', False):
                return "Error: " + results.get('message', 'Unknown error')
            devices = results.get('devices', [])
        
        if not devices:
            return "No devices found"
        
        summary_lines = []
        summary_lines.append("DEVICE SUMMARY:")
        summary_lines.append("=" * 50)
        
        for device in devices:
            device_line = "Device: " + device['device_name']
            tag_parts = []
            
            for tag_name, tag_data in device['tags'].items():
                tag_parts.append(tag_name + "=" + str(tag_data['value']))
            
            if tag_parts:
                device_line += " | " + ", ".join(tag_parts)
            
            summary_lines.append(device_line)
        
        summary_lines.append("=" * 50)
        summary_lines.append("Total devices: " + str(len(devices)))
        
        return "\n".join(summary_lines)
    
    def _create_error_result(self, message):
        """Helper method to create standardized error results"""
        return {
            'success': False,
            'message': message,
            'device_count': 0,
            'devices': []
        }
    
    def get_last_error(self):
        """Get the last error message"""
        return self.last_error
    
    def get_last_results(self):
        """Get the last browse results"""
        return self.last_results


# Convenience functions for easy external access
def browse_udt_runhours_and_description(folder_path):
    """
    Convenience function to browse UDTs and get RunHours and _Description
    
    Args:
        folder_path (str): Path to UDT folder
    
    Returns:
        dict: Browse results
    """
    browser = UDTTagBrowser()
    return browser.browse_udt_tags(folder_path, ["RunHours", "_Description"])


def browse_udt_custom_tags(folder_path, tag_members):
    """
    Convenience function to browse UDTs for custom tag members
    
    Args:
        folder_path (str): Path to UDT folder
        tag_members (list): List of tag member names to read
    
    Returns:
        dict: Browse results
    """
    browser = UDTTagBrowser()
    return browser.browse_udt_tags(folder_path, tag_members)


def print_udt_summary(folder_path, tag_members=None):
    """
    Convenience function to browse UDTs and print a summary
    
    Args:
        folder_path (str): Path to UDT folder
        tag_members (list): List of tag member names to read (optional)
    
    Returns:
        dict: Browse results
    """
    browser = UDTTagBrowser()
    results = browser.browse_udt_tags(folder_path, tag_members)
    
    if results['success']:
        print(browser.get_devices_summary(results))
    else:
        # Try nested search if direct approach fails
        print("Direct search failed, trying nested search...")
        nested_results = browser.browse_udt_tags_nested(folder_path, tag_members)
        if nested_results['success']:
            print(browser.get_devices_summary(nested_results))
            return nested_results
        else:
            print("Error: " + nested_results['message'])
    
    return results


# Example usage and testing
if __name__ == "__main__":
    # Test the package
    test_folder = "[edge]Boiler/Test"
    
    print("Testing UDT Tag Browser Package")
    print("=" * 50)
    
    # Test 1: Basic usage
    print("\nTest 1: Browse RunHours and _Description")
    results = browse_udt_runhours_and_description(test_folder)
    browser = UDTTagBrowser()
    print(browser.get_devices_summary(results))
    
    # Test 2: Custom tags
    print("\nTest 2: Browse custom tags")
    custom_results = browse_udt_custom_tags(test_folder, ["Running", "Faulted", "State"])
    print(browser.get_devices_summary(custom_results))
    
    # Test 3: Print summary function
    print("\nTest 3: Print summary function")
    print_udt_summary(test_folder)