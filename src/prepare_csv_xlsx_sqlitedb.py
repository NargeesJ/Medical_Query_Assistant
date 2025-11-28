import os
import pandas as pd
from sqlalchemy import create_engine, inspect
from utils.load_config import LoadConfig

class PrepareSQLFromTabularData:
    """
    A class that prepares SQL databases from CSV or XLSX files.
    
    This class reads each file, converts the data to a DataFrame, and then
    stores it as a table in a SQLite database. Each CSV/XLSX file gets its
    own separate database file with meaningful table names.
    """

    def __init__(self, files_dir):
        """
        Initialize an instance of PrepareSQLFromTabularData.

        Args:
            files_dir (str): The directory containing the CSV or XLSX files
        """
        self.files_dir = files_dir
        
        # Load configuration
        APPCFG = LoadConfig()
        self.db_folder = APPCFG.db_path
        
        # Create db folder if it doesn't exist
        os.makedirs(self.db_folder, exist_ok=True)

    def _get_table_name(self, filename):
        """
        Generate a meaningful table name from the filename.
        
        Args:
            filename (str): The CSV/XLSX filename
            
        Returns:
            str: Meaningful table name
        """
        # Remove file extension and convert to lowercase
        base_name = os.path.splitext(filename)[0].lower()
        
        # Replace spaces and special characters with underscores
        table_name = base_name.replace(' ', '_').replace('-', '_')
        
        # Ensure it starts with a letter (SQL requirement)
        if table_name[0].isdigit():
            table_name = 'table_' + table_name
            
        return table_name

    def _infer_column_types(self, df):
        """
        Infer and set correct column types for the DataFrame.
        
        Args:
            df (pd.DataFrame): Input DataFrame
            
        Returns:
            pd.DataFrame: DataFrame with corrected column types
        """
        for col in df.columns:
            # Try to convert to numeric if possible
            try:
                df[col] = pd.to_numeric(df[col])
            except (ValueError, TypeError):
                # If not numeric, keep as string but strip whitespace
                if df[col].dtype == 'object':
                    df[col] = df[col].astype(str).str.strip()
        
        return df

    def create_database_from_file(self, filename):
        """
        Create a SQLite database from a single CSV or XLSX file.
        
        Args:
            filename (str): Name of the CSV or XLSX file
        """
        file_path = os.path.join(self.files_dir, filename)
        
        # Determine database name from filename
        db_name = os.path.splitext(filename)[0].lower() + '.db'
        db_path = os.path.join(self.db_folder, db_name)
        
        # Create database engine
        engine = create_engine(f'sqlite:///{db_path}')
        
        try:
            # Read file based on extension
            print(f"\nProcessing {filename}...")
            
            if filename.endswith('.csv'):
                df = pd.read_csv(file_path)
            elif filename.endswith(('.xlsx', '.xls')):
                df = pd.read_excel(file_path)
            else:
                print(f"⚠ Skipping {filename} - unsupported file format")
                return
            
            # Clean column names (remove leading/trailing spaces, replace spaces with underscores)
            df.columns = df.columns.str.strip().str.replace(' ', '_').str.lower()
            
            # Infer and set correct column types
            df = self._infer_column_types(df)
            
            # Get meaningful table name
            table_name = self._get_table_name(filename)
            
            # Store data in database
            print(f"  Creating database: {db_name}")
            print(f"  Table name: {table_name}")
            df.to_sql(table_name, engine, if_exists='replace', index=False)
            
            # Verify the table was created and show info
            inspector = inspect(engine)
            tables = inspector.get_table_names()
            columns = inspector.get_columns(table_name)
            
            print(f"  ✓ Successfully created!")
            print(f"  - Rows: {len(df)}")
            print(f"  - Columns: {len(df.columns)}")
            print(f"  - Column details:")
            for col in columns:
                print(f"      • {col['name']}: {col['type']}")
            
        except Exception as e:
            print(f"  ✗ Error creating database from {filename}: {e}")

    def create_all_databases(self):
        """
        Create separate databases for all CSV and XLSX files in the folder.
        Each dataset gets its own .db file with a meaningful table name.
        """
        # Get all CSV and XLSX files
        supported_extensions = ['.csv', '.xlsx', '.xls']
        files = [f for f in os.listdir(self.files_dir) 
                if any(f.lower().endswith(ext) for ext in supported_extensions)]
        
        if not files:
            print(f"No CSV or XLSX files found in {self.files_dir}")
            return
        
        print("="*70)
        print(f"Found {len(files)} file(s) to process")
        print("="*70)
        
        # Create database for each file
        for file in files:
            self.create_database_from_file(file)
        
        print("\n" + "="*70)
        print("✓ All databases created successfully!")
        print(f"Database location: {self.db_folder}")
        print("="*70)
        
        # List all created databases
        db_files = [f for f in os.listdir(self.db_folder) if f.endswith('.db')]
        print(f"\nCreated databases:")
        for db_file in sorted(db_files):
            print(f"  • {db_file}")


if __name__ == "__main__":
    # Load configuration
    APPCFG = LoadConfig()
    
    # Define path to CSV/XLSX files
    FILES_DIR = APPCFG.files_path
    
    # Create instance and process all files
    processor = PrepareSQLFromTabularData(FILES_DIR)
    processor.create_all_databases()