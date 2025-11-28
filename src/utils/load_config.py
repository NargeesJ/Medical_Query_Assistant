import os
from dotenv import load_dotenv

class LoadConfig:
    """
    A class to load and manage application configuration.
    Loads settings from environment variables or uses default values.
    """
    
    def __init__(self):
        """Initialize configuration by loading environment variables."""
        # Load environment variables from .env file if it exists
        load_dotenv()
        
        # Get project root directory (parent of src folder)
        self.project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        
        # Set default paths
        self._set_paths()
    
    def _set_paths(self):
        """Set all configuration paths."""
        # Data directories
        self.data_dir = os.path.join(self.project_root, "data")
        self.files_path = os.path.join(self.data_dir, "csv_xlsx")
        self.db_path = os.path.join(self.data_dir, "sql")
        
        # Create directories if they don't exist
        os.makedirs(self.files_path, exist_ok=True)
        os.makedirs(self.db_path, exist_ok=True)
    
    def get_config_value(self, key, default=None):
        """
        Get a configuration value from environment variables.
        
        Args:
            key (str): The environment variable key
            default: Default value if key is not found
            
        Returns:
            The configuration value or default
        """
        return os.getenv(key, default)
    
    def display_config(self):
        """Display current configuration."""
        print("="*60)
        print("Application Configuration")
        print("="*60)
        print(f"Project Root: {self.project_root}")
        print(f"Data Directory: {self.data_dir}")
        print(f"CSV/XLSX Files Path: {self.files_path}")
        print(f"Database Path: {self.db_path}")
        print("="*60)


if __name__ == "__main__":
    # Test the configuration
    config = LoadConfig()
    config.display_config()