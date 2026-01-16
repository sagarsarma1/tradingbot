@echo off
echo Testing PostgreSQL installation...
psql --version
echo.
echo Testing connection...
psql -U postgres -h localhost -c "SELECT version();"
pause
