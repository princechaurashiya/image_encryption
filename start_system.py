"""
Startup script for the DNA Image Encryption System
"""

import subprocess
import sys
import os
import time
import webbrowser
import threading
import signal


class SystemManager:
    """Manages the startup and shutdown of the system"""
    
    def __init__(self):
        self.backend_process = None
        self.frontend_process = None
        self.running = True
    
    def check_dependencies(self):
        """Check if required dependencies are installed"""
        print("Checking dependencies...")
        
        try:
            import fastapi
            import uvicorn
            import streamlit
            import numpy
            import PIL
            import requests
            print("✅ All dependencies are installed")
            return True
        except ImportError as e:
            print(f"❌ Missing dependency: {e}")
            print("Please install dependencies: pip install -r requirements.txt")
            return False
    
    def start_backend(self):
        """Start the FastAPI backend"""
        print("Starting backend server...")
        
        try:
            # Change to backend directory
            backend_dir = os.path.join(os.path.dirname(__file__), 'backend')
            
            # Start uvicorn server
            self.backend_process = subprocess.Popen([
                sys.executable, '-m', 'uvicorn', 'main:app',
                '--reload', '--host', '0.0.0.0', '--port', '8000'
            ], cwd=backend_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            # Wait a bit for server to start
            time.sleep(3)
            
            # Check if process is still running
            if self.backend_process.poll() is None:
                print("✅ Backend server started on http://localhost:8000")
                return True
            else:
                print("❌ Failed to start backend server")
                return False
                
        except Exception as e:
            print(f"❌ Error starting backend: {e}")
            return False
    
    def start_frontend(self):
        """Start the Streamlit frontend"""
        print("Starting frontend application...")
        
        try:
            # Start streamlit
            frontend_path = os.path.join(os.path.dirname(__file__), 'frontend', 'app.py')
            
            self.frontend_process = subprocess.Popen([
                sys.executable, '-m', 'streamlit', 'run', frontend_path,
                '--server.port', '8501',
                '--server.address', '0.0.0.0'
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            # Wait a bit for server to start
            time.sleep(5)
            
            # Check if process is still running
            if self.frontend_process.poll() is None:
                print("✅ Frontend application started on http://localhost:8501")
                return True
            else:
                print("❌ Failed to start frontend application")
                return False
                
        except Exception as e:
            print(f"❌ Error starting frontend: {e}")
            return False
    
    def open_browser(self):
        """Open browser to the frontend"""
        print("Opening browser...")
        try:
            webbrowser.open('http://localhost:8501')
        except Exception as e:
            print(f"Could not open browser automatically: {e}")
            print("Please open http://localhost:8501 manually")
    
    def monitor_processes(self):
        """Monitor running processes"""
        while self.running:
            time.sleep(5)
            
            # Check backend
            if self.backend_process and self.backend_process.poll() is not None:
                print("⚠️  Backend process stopped unexpectedly")
                break
            
            # Check frontend
            if self.frontend_process and self.frontend_process.poll() is not None:
                print("⚠️  Frontend process stopped unexpectedly")
                break
    
    def shutdown(self):
        """Shutdown all processes"""
        print("\nShutting down system...")
        self.running = False
        
        if self.backend_process:
            print("Stopping backend server...")
            self.backend_process.terminate()
            try:
                self.backend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.backend_process.kill()
        
        if self.frontend_process:
            print("Stopping frontend application...")
            self.frontend_process.terminate()
            try:
                self.frontend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.frontend_process.kill()
        
        print("✅ System shutdown complete")
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        self.shutdown()
        sys.exit(0)
    
    def start_system(self):
        """Start the complete system"""
        print("=" * 60)
        print("DNA IMAGE ENCRYPTION SYSTEM - STARTUP")
        print("=" * 60)
        
        # Set up signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        # Check dependencies
        if not self.check_dependencies():
            return False
        
        # Create sample images if they don't exist
        if not os.path.exists('sample_images'):
            print("Creating sample images...")
            try:
                exec(open('create_sample_images.py').read())
            except Exception as e:
                print(f"Warning: Could not create sample images: {e}")
        
        # Start backend
        if not self.start_backend():
            return False
        
        # Start frontend
        if not self.start_frontend():
            self.shutdown()
            return False
        
        # Open browser
        self.open_browser()
        
        print("\n" + "=" * 60)
        print("SYSTEM STARTED SUCCESSFULLY!")
        print("=" * 60)
        print("Backend API: http://localhost:8000")
        print("Frontend UI: http://localhost:8501")
        print("API Docs: http://localhost:8000/docs")
        print("\nPress Ctrl+C to stop the system")
        print("=" * 60)
        
        # Monitor processes
        try:
            self.monitor_processes()
        except KeyboardInterrupt:
            pass
        finally:
            self.shutdown()
        
        return True


def main():
    """Main function"""
    manager = SystemManager()
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == 'test':
            # Run tests instead of starting system
            print("Running tests...")
            exec(open('run_tests.py').read())
            return
        elif command == 'backend':
            # Start only backend
            if manager.check_dependencies():
                manager.start_backend()
                try:
                    while True:
                        time.sleep(1)
                except KeyboardInterrupt:
                    manager.shutdown()
            return
        elif command == 'frontend':
            # Start only frontend
            if manager.check_dependencies():
                manager.start_frontend()
                try:
                    while True:
                        time.sleep(1)
                except KeyboardInterrupt:
                    manager.shutdown()
            return
    
    # Start complete system
    success = manager.start_system()
    
    if not success:
        print("Failed to start system. Please check the error messages above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
