import os
import time
import subprocess
import sys

def main():
    print("=== Testing BreastPath AI Backend ===")
    
    # 1. Start uvicorn server in a separate process
    # Make sure we run in the backend_hf directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    app_path = os.path.join(script_dir, "app.py")
    
    print(f"Starting server from {app_path} on http://127.0.0.1:7860...")
    
    # Check for virtual environment python executable to run uvicorn
    python_exe = os.path.join(script_dir, "venv", "Scripts", "python.exe")
    if not os.path.exists(python_exe):
        python_exe = sys.executable

    server_process = subprocess.Popen(
        [python_exe, "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "7860"],
        cwd=script_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # Give the server 3 seconds to spin up
    time.sleep(3)
    
    try:
        # 2. Check health endpoint
        print("\nSending request to health endpoint...")
        health_resp = requests.get("http://127.0.0.1:7860/health", timeout=5)
        print(f"Status Code: {health_resp.status_code}")
        print(f"Response: {health_resp.json()}")
        
        # 3. Check predict endpoint with a sample file if it exists
        # We can find a sample file in VGG19/GradCAM_Results/benign/
        base_dir = os.path.dirname(script_dir)
        sample_img = os.path.join(base_dir, "VGG19/GradCAM_Results/benign/Image_270_both_flip_0003_gradcam.png")
        
        if os.path.exists(sample_img):
            print(f"\nFound sample image at {sample_img}")
            print("Sending request to predict endpoint...")
            
            # Since the file is huge, let's open it and send
            with open(sample_img, "rb") as f:
                files = {"file": ("Image_270_both_flip_0003_gradcam.png", f, "image/png")}
                pred_resp = requests.post("http://127.0.0.1:7860/predict", files=files, timeout=10)
                
            print(f"Status Code: {pred_resp.status_code}")
            if pred_resp.status_code == 200:
                result = pred_resp.json()
                print("Prediction Success!")
                print(f"Prediction Label: {result['prediction']}")
                print(f"Malignant Score: {result['probabilities']['malignant']:.4f}")
                print(f"Benign Score: {result['probabilities']['benign']:.4f}")
                print(f"Heatmap Base64 length: {len(result['heatmap'])}")
            else:
                print("Prediction failed:", pred_resp.text)
        else:
            print(f"\nSample image not found at {sample_img}. Skipping predict test.")
            
    except Exception as e:
        print(f"\nAn error occurred during testing: {e}")
        print("\n=== Uvicorn Server Logs ===")
        try:
            # Read stdout/stderr from server process
            stdout, stderr = server_process.communicate(timeout=2)
            print("Server STDOUT:")
            print(stdout)
            print("Server STDERR:")
            print(stderr)
        except Exception as read_err:
            print(f"Could not read server logs: {read_err}")
        
    finally:
        # Kill the server
        print("\nStopping uvicorn server...")
        server_process.terminate()
        server_process.wait()
        print("Server stopped.")

if __name__ == "__main__":
    # Make sure requests is installed
    try:
        import requests
    except ImportError:
        print("Installing requests library for testing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "requests"])
        import requests
    main()
