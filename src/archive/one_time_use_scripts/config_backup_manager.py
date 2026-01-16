"""
Configuration Backup Manager
Safely manages configuration files with automatic backups
"""

import os
import shutil
import datetime
from pathlib import Path


class ConfigBackupManager:
    """Manages configuration file backups and safe updates"""
    
    def __init__(self):
        self.backup_dir = Path("config_backups")
        self.backup_dir.mkdir(exist_ok=True)
    
    def backup_existing_file(self, file_path):
        """Create a backup of existing configuration file"""
        file_path = Path(file_path)
        
        if not file_path.exists():
            return None
        
        # Create timestamped backup
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{file_path.name}.backup_{timestamp}"
        backup_path = self.backup_dir / backup_name
        
        # Copy file to backup
        shutil.copy2(file_path, backup_path)
        print(f"✅ Backed up {file_path} to {backup_path}")
        
        return backup_path
    
    def safe_update_env_file(self, new_env_content, backup_existing=True):
        """Safely update .env file with backup"""
        env_path = Path(".env")
        
        # Backup existing file if it exists
        if backup_existing and env_path.exists():
            backup_path = self.backup_existing_file(env_path)
            print(f"📁 Existing .env backed up to: {backup_path}")
        
        # Check if .env already has database configuration
        if env_path.exists():
            existing_content = env_path.read_text()
            
            # Check if database configuration already exists
            if any(key in existing_content for key in ['DB_HOST', 'DB_NAME', 'DB_USER']):
                print("⚠️  Database configuration already exists in .env file")
                print("   Updating only missing database variables...")
                
                # Merge existing content with new database settings
                updated_content = self.merge_env_configs(existing_content, new_env_content)
                
                # Write merged content
                env_path.write_text(updated_content)
                print("✅ Updated .env file with database configuration")
                return True
            else:
                # Append database configuration to existing file
                print("📝 Adding database configuration to existing .env file")
                updated_content = existing_content + "\n\n" + new_env_content
                env_path.write_text(updated_content)
                print("✅ Added database configuration to .env file")
                return True
        else:
            # Create new .env file
            print("📝 Creating new .env file with database configuration")
            env_path.write_text(new_env_content)
            print("✅ Created .env file with database configuration")
            return True
    
    def merge_env_configs(self, existing_content, new_content):
        """Merge existing .env with new database configuration"""
        existing_lines = existing_content.strip().split('\n')
        new_lines = new_content.strip().split('\n')
        
        # Parse existing variables
        existing_vars = {}
        for line in existing_lines:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                existing_vars[key.strip()] = value.strip()
        
        # Parse new variables
        new_vars = {}
        for line in new_lines:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                new_vars[key.strip()] = value.strip()
        
        # Merge (new vars override existing)
        merged_vars = {**existing_vars, **new_vars}
        
        # Reconstruct content
        merged_lines = []
        for key, value in merged_vars.items():
            merged_lines.append(f"{key}={value}")
        
        return '\n'.join(merged_lines)
    
    def list_backups(self):
        """List all available backups"""
        if not self.backup_dir.exists():
            print("No backup directory found")
            return []
        
        backups = list(self.backup_dir.glob("*.backup_*"))
        if not backups:
            print("No backups found")
            return []
        
        print("Available backups:")
        for backup in sorted(backups):
            print(f"  📁 {backup.name}")
        
        return backups
    
    def restore_backup(self, backup_name):
        """Restore from a specific backup"""
        backup_path = self.backup_dir / backup_name
        
        if not backup_path.exists():
            print(f"❌ Backup {backup_name} not found")
            return False
        
        # Backup current .env if it exists
        env_path = Path(".env")
        if env_path.exists():
            self.backup_existing_file(env_path)
        
        # Restore from backup
        shutil.copy2(backup_path, env_path)
        print(f"✅ Restored .env from {backup_name}")
        return True
    
    def create_sample_env_with_db(self):
        """Create a sample .env file with database configuration"""
        sample_content = """# Database Configuration for Trading Bot
DB_HOST=localhost
DB_PORT=5432
DB_NAME=trading_bot
DB_USER=trading_bot_user
DB_PASSWORD=trading123

# Admin credentials (for setup only)
DB_ADMIN_USER=postgres
DB_ADMIN_PASSWORD=your_postgres_password_here

# Trading Bot Configuration
USE_SANDBOX=TRUE
UPSTOX_SANDBOX_TOKEN=your_sandbox_token_here

# Upstox Live Credentials (for live trading)
UPSTOX_API_KEY=your_api_key_here
UPSTOX_API_SECRET=your_api_secret_here
UPSTOX_REDIRECT_URI=http://127.0.0.1:5000/callback
UPSTOX_TOTP_SEED=your_totp_seed_here
"""
        
        return sample_content


def main():
    """Main function for configuration backup management"""
    manager = ConfigBackupManager()
    
    print("Configuration Backup Manager")
    print("="*40)
    
    # List available backups
    manager.list_backups()
    
    # Create sample .env with database configuration
    print("\nCreating sample .env with database configuration...")
    sample_content = manager.create_sample_env_with_db()
    
    # Save sample to file
    with open(".env.sample", "w") as f:
        f.write(sample_content)
    
    print("✅ Created .env.sample with database configuration template")
    print("\nTo restore your original configuration:")
    print("1. Copy your original Upstox settings")
    print("2. Add the database configuration from .env.sample")
    print("3. Update with your actual passwords")


if __name__ == "__main__":
    main()