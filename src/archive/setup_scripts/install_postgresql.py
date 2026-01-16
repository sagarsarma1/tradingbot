"""
PostgreSQL Installation Guide and Automated Setup Script
Helps install and configure PostgreSQL for the trading bot
"""

import os
import platform
import subprocess
import sys


def detect_os():
    """Detect the operating system"""
    system = platform.system().lower()
    if system == "windows":
        return "windows"
    elif system == "darwin":
        return "macos"
    elif system == "linux":
        return "linux"
    else:
        return "unknown"


def install_postgresql_windows():
    """Install PostgreSQL on Windows"""
    print("PostgreSQL Installation for Windows")
    print("="*40)
    
    print("\n1. Download PostgreSQL:")
    print("   - Go to: https://www.postgresql.org/download/windows/")
    print("   - Download the latest version (16.x recommended)")
    
    print("\n2. Run the installer as Administrator:")
    print("   - Right-click the installer and select 'Run as administrator'")
    print("   - Follow the installation wizard")
    
    print("\n3. Installation Steps:")
    print("   a) Accept the license agreement")
    print("   b) Choose components (select all)")
    print("   c) Set installation directory (default is fine)")
    print("   d) Set data directory (default is fine)")
    print("   e) Set password for 'postgres' user (remember this!)")
    print("   f) Set port (5432 is default)")
    print("   g) Choose locale (default is fine)")
    print("   h) Complete installation")
    
    print("\n4. After Installation:")
    print("   - PostgreSQL service should start automatically")
    print("   - You can access pgAdmin from Start Menu")
    
    print("\n5. Verify Installation:")
    print("   - Open Command Prompt")
    print("   - Run: psql --version")
    print("   - Should show PostgreSQL version")
    
    print("\n6. Test Connection:")
    print("   - Run: psql -U postgres -h localhost")
    print("   - Enter the password you set during installation")
    print("   - Should connect to PostgreSQL")
    
    # Try to create a simple batch file for testing
    try:
        with open("test_postgresql.bat", "w") as f:
            f.write("""@echo off
echo Testing PostgreSQL installation...
psql --version
echo.
echo Testing connection...
psql -U postgres -h localhost -c "SELECT version();"
pause
""")
        print("\n7. I've created 'test_postgresql.bat' - run this to test your installation!")
        
    except Exception as e:
        print(f"Could not create test file: {e}")


def install_postgresql_macos():
    """Install PostgreSQL on macOS"""
    print("PostgreSQL Installation for macOS")
    print("="*40)
    
    print("\nOption 1: Using Homebrew (Recommended)")
    print("1. Install Homebrew if not installed:")
    print("   /bin/bash -c \"$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\"")
    
    print("\n2. Install PostgreSQL:")
    print("   brew install postgresql@16")
    
    print("\n3. Start PostgreSQL service:")
    print("   brew services start postgresql@16")
    
    print("\n4. Create a database user:")
    print("   createuser --interactive")
    print("   (Choose a username and make it a superuser)")
    
    print("\n5. Create database:")
    print("   createdb trading_bot")
    
    print("\nOption 2: Using Official Installer")
    print("1. Download from: https://www.postgresql.org/download/macosx/")
    print("2. Run the installer and follow setup wizard")
    print("3. PostgreSQL will be installed with pgAdmin")
    
    print("\n6. Test Installation:")
    print("   psql --version")
    print("   psql -U postgres")
    
    # Create test script
    try:
        with open("test_postgresql.sh", "w") as f:
            f.write("""#!/bin/bash
echo "Testing PostgreSQL installation..."
psql --version
echo ""
echo "Testing connection..."
psql -U postgres -c "SELECT version();"
""")
        os.chmod("test_postgresql.sh", 0o755)
        print("\n7. I've created 'test_postgresql.sh' - run: ./test_postgresql.sh")
        
    except Exception as e:
        print(f"Could not create test script: {e}")


def install_postgresql_linux():
    """Install PostgreSQL on Linux"""
    print("PostgreSQL Installation for Linux")
    print("="*40)
    
    # Detect Linux distribution
    try:
        with open("/etc/os-release", "r") as f:
            os_release = f.read().lower()
        
        if "ubuntu" in os_release or "debian" in os_release:
            return install_postgresql_ubuntu_debian()
        elif "centos" in os_release or "rhel" in os_release or "fedora" in os_release:
            return install_postgresql_centos_rhel()
        else:
            print("Unknown Linux distribution. Please install PostgreSQL manually.")
            return False
            
    except FileNotFoundError:
        print("Could not detect Linux distribution. Please install PostgreSQL manually.")
        return False


def install_postgresql_ubuntu_debian():
    """Install PostgreSQL on Ubuntu/Debian"""
    print("Installing PostgreSQL on Ubuntu/Debian")
    
    print("\n1. Update package list:")
    print("   sudo apt-get update")
    
    print("\n2. Install PostgreSQL:")
    print("   sudo apt-get install postgresql postgresql-contrib")
    
    print("\n3. Start PostgreSQL service:")
    print("   sudo systemctl start postgresql")
    print("   sudo systemctl enable postgresql")
    
    print("\n4. Switch to postgres user:")
    print("   sudo -i -u postgres")
    
    print("\n5. Create database user:")
    print("   createuser --interactive trading_bot_user")
    print("   (Choose YES for superuser)")
    
    print("\n6. Create database:")
    print("   createdb trading_bot")
    
    print("\n7. Exit postgres user:")
    print("   exit")
    
    print("\n8. Test installation:")
    print("   psql --version")
    print("   sudo -u postgres psql -c \"SELECT version();\"")
    
    # Create test script
    try:
        with open("test_postgresql.sh", "w") as f:
            f.write("""#!/bin/bash
echo "Testing PostgreSQL installation..."
psql --version
echo ""
echo "Testing connection..."
sudo -u postgres psql -c "SELECT version();"
""")
        os.chmod("test_postgresql.sh", 0o755)
        print("\n9. I've created 'test_postgresql.sh' - run: ./test_postgresql.sh")
        
    except Exception as e:
        print(f"Could not create test script: {e}")


def install_postgresql_centos_rhel():
    """Install PostgreSQL on CentOS/RHEL/Fedora"""
    print("Installing PostgreSQL on CentOS/RHEL/Fedora")
    
    print("\nFor CentOS/RHEL 8+ or Fedora:")
    print("1. Install PostgreSQL:")
    print("   sudo dnf install postgresql postgresql-server postgresql-contrib")
    
    print("\n2. Initialize database:")
    print("   sudo postgresql-setup --initdb")
    
    print("\n3. Start and enable service:")
    print("   sudo systemctl start postgresql")
    print("   sudo systemctl enable postgresql")
    
    print("\n4. Switch to postgres user:")
    print("   sudo -i -u postgres")
    
    print("\n5. Create database user:")
    print("   createuser --interactive trading_bot_user")
    
    print("\n6. Create database:")
    print("   createdb trading_bot")
    
    print("\nFor older CentOS/RHEL 7:")
    print("1. Add PostgreSQL repository:")
    print("   sudo yum install https://download.postgresql.org/pub/repos/yum/reporpms/EL-7-x86_64/pgdg-redhat-repo-latest.noarch.rpm")
    
    print("\n2. Install PostgreSQL:")
    print("   sudo yum install postgresql96-server postgresql96-contrib")
    
    print("\n3. Initialize and start:")
    print("   sudo /usr/pgsql-9.6/bin/postgresql96-setup initdb")
    print("   sudo systemctl start postgresql-9.6")
    print("   sudo systemctl enable postgresql-9.6")
    
    print("\n4. Follow steps 4-6 above for user/database creation")


def run_postgresql_setup():
    """Run the database setup script"""
    print("\n" + "="*50)
    print("Running Database Setup")
    print("="*50)
    
    try:
        # Import and run the database setup
        sys.path.append('.')
        from database_setup import main as setup_main
        
        print("Starting database setup...")
        setup_main()
        
    except Exception as e:
        print(f"Database setup failed: {e}")
        print("\nPlease ensure PostgreSQL is installed and running, then try again.")


def main():
    """Main installation guide"""
    print("PostgreSQL Installation Guide for Trading Bot")
    print("="*60)
    print("This script will guide you through PostgreSQL installation")
    print("and setup for the enhanced trading bot with database.")
    
    os_type = detect_os()
    
    if os_type == "windows":
        install_postgresql_windows()
    elif os_type == "macos":
        install_postgresql_macos()
    elif os_type == "linux":
        install_postgresql_linux()
    else:
        print("Unsupported operating system.")
        print("Please install PostgreSQL manually from: https://www.postgresql.org/download/")
        return
    
    print("\n" + "="*60)
    print("After PostgreSQL Installation")
    print("="*60)
    
    print("\n1. Test your installation:")
    if os_type == "windows":
        print("   - Run: test_postgresql.bat")
    else:
        print("   - Run: ./test_postgresql.sh")
    
    print("\n2. If installation is successful, run database setup:")
    print("   python install_postgresql.py")
    print("   (Choose option to run database setup)")
    
    print("\n3. Configure your .env file with database credentials")
    
    print("\n4. Run the enhanced trading bot:")
    print("   python enhanced_trading_bot_with_db.py")
    
    # Ask if user wants to run setup
    print("\n" + "="*60)
    response = input("Do you want to run the database setup now? (y/n): ")
    
    if response.lower() in ['y', 'yes']:
        run_postgresql_setup()
    else:
        print("\nYou can run the database setup later with:")
        print("python database_setup.py")


if __name__ == "__main__":
    main()