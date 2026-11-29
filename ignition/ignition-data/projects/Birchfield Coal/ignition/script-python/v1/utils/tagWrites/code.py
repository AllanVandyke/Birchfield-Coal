import time
import threading

def momentaryWrite(tagPath, onValue=1, offValue=0, delayMs=2000):
    """
    Perform a momentary tag write - write a value, wait, then write it back
    
    Args:
        tagPath (str): Path to the tag to write
        onValue: Value to write initially (default: 1)
        offValue: Value to write after delay (default: 0)
        delayMs (int): Delay in milliseconds before writing off value (default: 2000)
    
    Returns:
        dict: Result dictionary with success status and message
    """
    
    try:
        # Write the ON value immediately
        write_result = system.tag.writeBlocking([tagPath], [onValue])
        
        # Handle different result object types
        result_obj = write_result[0]
        if hasattr(result_obj, 'quality'):
            # QualityValue object
            if not result_obj.quality.isGood():
                return {
                    'success': False,
                    'message': 'Failed to write ON value: ' + str(result_obj.quality)
                }
        elif hasattr(result_obj, 'isGood'):
            # Quality object directly
            if not result_obj.isGood():
                return {
                    'success': False,
                    'message': 'Failed to write ON value: ' + str(result_obj)
                }
        else:
            # Assume success if we can't determine quality
            print("Warning: Could not determine write quality, assuming success")
        
        print("Wrote ON value (" + str(onValue) + ") to " + tagPath)
        
        # Define the delayed write function
        def delayed_write():
            try:
                time.sleep(delayMs / 1000.0)  # Convert ms to seconds
                off_result = system.tag.writeBlocking([tagPath], [offValue])
                
                # Handle different result object types
                result_obj = off_result[0]
                if hasattr(result_obj, 'quality'):
                    if result_obj.quality.isGood():
                        print("Wrote OFF value (" + str(offValue) + ") to " + tagPath)
                    else:
                        print("Failed to write OFF value: " + str(result_obj.quality))
                elif hasattr(result_obj, 'isGood'):
                    if result_obj.isGood():
                        print("Wrote OFF value (" + str(offValue) + ") to " + tagPath)
                    else:
                        print("Failed to write OFF value: " + str(result_obj))
                else:
                    print("Wrote OFF value (" + str(offValue) + ") to " + tagPath + " (quality unknown)")
                    
            except Exception as e:
                print("Error in delayed write: " + str(e))
        
        # Start the delayed write in a separate thread
        thread = threading.Thread(target=delayed_write)
        thread.daemon = True  # Dies with the main process
        thread.start()
        
        return {
            'success': True,
            'message': 'Momentary write initiated successfully'
        }
        
    except Exception as e:
        return {
            'success': False,
            'message': 'Error in momentary write: ' + str(e)
        }


def momentaryWriteMultiple(tagPaths, onValues=None, offValues=None, delayMs=2000):
    """
    Perform momentary writes on multiple tags simultaneously
    
    Args:
        tagPaths (list): List of tag paths
        onValues (list): List of ON values (if None, uses 1 for all)
        offValues (list): List of OFF values (if None, uses 0 for all)
        delayMs (int): Delay in milliseconds
    
    Returns:
        dict: Result dictionary with success status and details
    """
    
    try:
        if not isinstance(tagPaths, list):
            tagPaths = [tagPaths]
        
        num_tags = len(tagPaths)
        
        # Set default values if not provided
        if onValues is None:
            onValues = [1] * num_tags
        elif not isinstance(onValues, list):
            onValues = [onValues] * num_tags
        
        if offValues is None:
            offValues = [0] * num_tags
        elif not isinstance(offValues, list):
            offValues = [offValues] * num_tags
        
        # Ensure all lists are the same length
        if len(onValues) != num_tags:
            onValues = onValues[:num_tags] + [1] * (num_tags - len(onValues))
        if len(offValues) != num_tags:
            offValues = offValues[:num_tags] + [0] * (num_tags - len(offValues))
        
        # Write all ON values immediately
        write_result = system.tag.writeBlocking(tagPaths, onValues)
        
        failed_writes = []
        for i, result in enumerate(write_result):
            # Handle different result object types
            is_good = False
            if hasattr(result, 'quality'):
                is_good = result.quality.isGood()
            elif hasattr(result, 'isGood'):
                is_good = result.isGood()
            else:
                is_good = True  # Assume success if we can't determine
            
            if not is_good:
                failed_writes.append(tagPaths[i])
            else:
                print("Wrote ON value (" + str(onValues[i]) + ") to " + tagPaths[i])
        
        if failed_writes:
            return {
                'success': False,
                'message': 'Failed to write ON values to: ' + str(failed_writes)
            }
        
        # Define the delayed write function
        def delayed_write_multiple():
            try:
                time.sleep(delayMs / 1000.0)
                off_result = system.tag.writeBlocking(tagPaths, offValues)
                
                for i, result in enumerate(off_result):
                    # Handle different result object types
                    is_good = False
                    if hasattr(result, 'quality'):
                        is_good = result.quality.isGood()
                        quality_str = str(result.quality)
                    elif hasattr(result, 'isGood'):
                        is_good = result.isGood()
                        quality_str = str(result)
                    else:
                        is_good = True
                        quality_str = "unknown"
                    
                    if is_good:
                        print("Wrote OFF value (" + str(offValues[i]) + ") to " + tagPaths[i])
                    else:
                        print("Failed to write OFF value to " + tagPaths[i] + ": " + quality_str)
                        
            except Exception as e:
                print("Error in delayed multiple write: " + str(e))
        
        # Start the delayed write in a separate thread
        thread = threading.Thread(target=delayed_write_multiple)
        thread.daemon = True
        thread.start()
        
        return {
            'success': True,
            'message': 'Momentary writes initiated for ' + str(num_tags) + ' tags'
        }
        
    except Exception as e:
        return {
            'success': False,
            'message': 'Error in multiple momentary write: ' + str(e)
        }


def pulsedWrite(tagPath, pulseValue=1, restValue=0, pulseCount=1, pulseWidthMs=500, intervalMs=1000):
    """
    Perform repeated pulsed writes - useful for multiple momentary actions
    
    Args:
        tagPath (str): Path to the tag
        pulseValue: Value to write during pulse
        restValue: Value to write between pulses
        pulseCount (int): Number of pulses to send
        pulseWidthMs (int): Width of each pulse in milliseconds
        intervalMs (int): Interval between pulse starts in milliseconds
    
    Returns:
        dict: Result dictionary
    """
    
    try:
        def pulse_sequence():
            try:
                for pulse_num in range(pulseCount):
                    # Write pulse value
                    system.tag.writeBlocking([tagPath], [pulseValue])
                    print("Pulse " + str(pulse_num + 1) + ": wrote " + str(pulseValue) + " to " + tagPath)
                    
                    # Wait for pulse width
                    time.sleep(pulseWidthMs / 1000.0)
                    
                    # Write rest value
                    system.tag.writeBlocking([tagPath], [restValue])
                    print("Pulse " + str(pulse_num + 1) + ": wrote " + str(restValue) + " to " + tagPath)
                    
                    # Wait for interval (if not the last pulse)
                    if pulse_num < pulseCount - 1:
                        time.sleep((intervalMs - pulseWidthMs) / 1000.0)
                        
            except Exception as e:
                print("Error in pulse sequence: " + str(e))
        
        # Start pulse sequence in separate thread
        thread = threading.Thread(target=pulse_sequence)
        thread.daemon = True
        thread.start()
        
        return {
            'success': True,
            'message': 'Pulsed write sequence initiated: ' + str(pulseCount) + ' pulses'
        }
        
    except Exception as e:
        return {
            'success': False,
            'message': 'Error in pulsed write: ' + str(e)
        }


# Convenience functions for common use cases
def startButton(tagPath, delayMs=2000):
    """Convenience function for start button (1 then 0)"""
    return momentaryWrite(tagPath, onValue=1, offValue=0, delayMs=delayMs)


def stopButton(tagPath, delayMs=2000):
    """Convenience function for stop button (0 then 1, or False then True)"""
    return momentaryWrite(tagPath, onValue=0, offValue=1, delayMs=delayMs)


def resetButton(tagPath, delayMs=1000):
    """Convenience function for reset button (True then False)"""
    return momentaryWrite(tagPath, onValue=True, offValue=False, delayMs=delayMs)


# Example usage and testing
if __name__ == "__main__":
    # Test the functions
    test_tag = "[edge]Test/MomentaryTest"
    
    print("Testing momentary write functions...")
    
    # Test basic momentary write
    result = momentaryWrite(test_tag, onValue=1, offValue=0, delayMs=2000)
    print("Basic test result: " + str(result))
    
    # Test convenience function
    result2 = startButton(test_tag, delayMs=1500)
    print("Start button test result: " + str(result2))