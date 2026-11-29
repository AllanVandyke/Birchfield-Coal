# Button actionPerformed script to populate custom property with UDT data

def populate_custom_property_with_udts(event, custom_prop_path, folder_path):
    """
    Button event handler that browses UDT folder and stores results in a custom property
    
    Args:
        event: Button event object
        custom_prop_path (str): Path to custom property (e.g., "udtData", "session.custom.deviceList")
        folder_path (str): Path to UDT folder to browse
    """
    
    from v1.utils.udtTagBrowser import UDTTagBrowser
    
    # Tag members to read
    tag_members = ["RunHours", "_Description"]
    
    try:
        # Browse the UDT folder
        browser = UDTTagBrowser()
        results = browser.browse_udt_tags(folder_path, tag_members)
        
        if not results['success']:
            # Try nested search if direct approach fails
            print("Direct search failed, trying nested search...")
            results = browser.browse_udt_tags_nested(folder_path, tag_members)
            
            if not results['success']:
                print("Error browsing UDTs: " + results['message'])
                return False
        
        print("Found " + str(results['device_count']) + " UDT devices")
        
        # Build flex repeater format data
        flex_instances = []
        
        for device in results['devices']:
            device_name = device['device_name']
            tags = device['tags']
            
            # Check if device has the required tags
            if 'RunHours' in tags and '_Description' in tags:
                runhours_tag = tags['RunHours']
                description_tag = tags['_Description']
                
                # Create flex repeater instance format
                instance = {
                    "instanceStyle": {
                        "classes": ""
                    },
                    "instancePosition": {},
                    "align": "left",
                    "tagPath": runhours_tag['path'],
                    "text": str(description_tag['value']) if description_tag['value'] is not None else device_name
                }
                
                flex_instances.append(instance)
                print("Added instance: " + device_name + " -> " + str(description_tag['value']))
            else:
                print("Skipping device " + device_name + " - missing required tags")
        
        # Store results in custom property
        if custom_prop_path.startswith("session."):
            # Session custom property
            prop_parts = custom_prop_path.split(".", 2)  # ['session', 'custom', 'propertyName']
            if len(prop_parts) >= 3:
                setattr(event.source.session.custom, prop_parts[2], flex_instances)
            else:
                print("Invalid session custom property path: " + custom_prop_path)
                return False
        else:
            # View custom property (assumes it's on the current view)
            setattr(event.source.session.props.primary.view.custom, custom_prop_path, flex_instances)
        
        print("Successfully stored " + str(len(flex_instances)) + " instances in custom property: " + custom_prop_path)
        return True
        
    except Exception as e:
        print("Error in populate_custom_property_with_udts: " + str(e))
        import traceback
        traceback.print_exc()
        return False


def populate_custom_property_advanced(event, custom_prop_path, folder_path, tag_config=None):
    """
    Advanced version with more configuration options
    
    Args:
        event: Button event object
        custom_prop_path (str): Path to custom property
        folder_path (str): Path to UDT folder
        tag_config (dict): Configuration for tag mapping (optional)
    """
    
    from v1.utils.udtTagBrowser import UDTTagBrowser
    
    # Default configuration
    if tag_config is None:
        tag_config = {
            'tag_path_member': 'RunHours',
            'text_member': '_Description',
            'required_members': ['RunHours', '_Description'],
            'default_text': None,
            'include_raw_data': False  # Whether to include full tag data
        }
    
    try:
        # Extract configuration
        tag_path_member = tag_config.get('tag_path_member', 'RunHours')
        text_member = tag_config.get('text_member', '_Description')
        required_members = tag_config.get('required_members', [tag_path_member, text_member])
        default_text = tag_config.get('default_text', None)
        include_raw_data = tag_config.get('include_raw_data', False)
        
        # Get all unique tag members needed
        all_members = list(set(required_members + [tag_path_member, text_member]))
        
        # Browse the UDT folder
        browser = UDTTagBrowser()
        results = browser.browse_udt_tags(folder_path, all_members)
        
        if not results['success']:
            results = browser.browse_udt_tags_nested(folder_path, all_members)
            if not results['success']:
                print("Error browsing UDTs: " + results['message'])
                return False
        
        print("Found " + str(results['device_count']) + " UDT devices")
        
        # Build output data
        output_data = []
        
        for device in results['devices']:
            device_name = device['device_name']
            tags = device['tags']
            
            # Check if device has all required tags
            has_required = all(member in tags for member in required_members)
            
            if has_required:
                # Get tag path
                tag_path = tags[tag_path_member]['path'] if tag_path_member in tags else ""
                
                # Get display text
                if text_member in tags and tags[text_member]['value'] is not None:
                    display_text = str(tags[text_member]['value'])
                elif default_text is not None:
                    display_text = default_text
                else:
                    display_text = device_name
                
                # Create instance
                instance = {
                    "instanceStyle": {
                        "classes": ""
                    },
                    "instancePosition": {},
                    "align": "left",
                    "tagPath": tag_path,
                    "text": display_text
                }
                
                # Include raw data if requested
                if include_raw_data:
                    instance["rawData"] = {
                        "deviceName": device_name,
                        "tags": tags
                    }
                
                output_data.append(instance)
                print("Added instance: " + device_name + " -> " + display_text)
            else:
                missing = [m for m in required_members if m not in tags]
                print("Skipping device " + device_name + " - missing tags: " + str(missing))
        
        # Store results in custom property
        if custom_prop_path.startswith("session."):
            # Session custom property
            prop_parts = custom_prop_path.split(".", 2)
            if len(prop_parts) >= 3:
                setattr(event.source.session.custom, prop_parts[2], output_data)
            else:
                print("Invalid session custom property path: " + custom_prop_path)
                return False
        else:
            # View custom property
            setattr(event.source.session.props.primary.view.custom, custom_prop_path, output_data)
        
        print("Successfully stored " + str(len(output_data)) + " instances in custom property: " + custom_prop_path)
        return True
        
    except Exception as e:
        print("Error in populate_custom_property_advanced: " + str(e))
        import traceback
        traceback.print_exc()
        return False


# Example usage for button actionPerformed event:

# BASIC USAGE - Copy this to your button's actionPerformed script:
"""
def runAction(self, event):
    from v1.utils.customPropPopulator import populate_custom_property_with_udts
    
    folder_path = "[edge]Boiler/Test"
    custom_prop_path = "udtDevices"  # View custom property
    # OR: custom_prop_path = "session.custom.udtDevices"  # Session custom property
    
    populate_custom_property_with_udts(event, custom_prop_path, folder_path)
"""

# ADVANCED USAGE:
"""
def runAction(self, event):
    from v1.utils.customPropPopulator import populate_custom_property_advanced
    
    folder_path = "[edge]Boiler/Test"
    custom_prop_path = "session.custom.deviceList"
    
    tag_config = {
        'tag_path_member': 'RunHours',
        'text_member': '_Description', 
        'required_members': ['RunHours', '_Description'],
        'default_text': 'Unknown Device',
        'include_raw_data': True  # Include full tag data for advanced use
    }
    
    success = populate_custom_property_advanced(event, custom_prop_path, folder_path, tag_config)
    if success:
        print("Custom property updated successfully!")
"""

# PARAMETERIZED VERSION:
"""
def runAction(self, event):
    from v1.utils.customPropPopulator import populate_custom_property_with_udts
    
    # Get parameters from component properties or session
    folder_path = self.parent.getComponent("FolderPathInput").text
    custom_prop_path = "session.custom.udtData"  # Store in session for cross-view access
    
    populate_custom_property_with_udts(event, custom_prop_path, folder_path)
"""