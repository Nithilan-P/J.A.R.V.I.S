from AppOpener import open as app_open

def open_software(app_name):
    """Attempt to open an application by name."""
    try:
        print(f"Executing OS command to open: {app_name}")
        # match_closest allows AppOpener to find the best match for the app name
        app_open(app_name, match_closest=True)
        return True
    except Exception as e:
        print(f"Error opening {app_name}: {e}")
        return False
