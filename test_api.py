import requests
from pathlib import Path


def test_health_endpoint():
    """Test the health check endpoint"""
    print("\n" + "="*50)
    print("Testing Health Endpoint")
    print("="*50)

    response = requests.get("http://localhost:8000/health")

    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")

    return response.status_code == 200


def test_predict_endpoint(fundus_path: str, external_path: str):
    """Test the prediction endpoint"""
    print("\n" + "="*50)
    print("Testing Predict Endpoint")
    print("="*50)

    if not Path(fundus_path).exists():
        print(f"Error: Fundus image not found at {fundus_path}")
        return False

    if not Path(external_path).exists():
        print(f"Error: External image not found at {external_path}")
        return False

    files = {
        'fundus_image': open(fundus_path, 'rb'),
        'external_eye_image': open(external_path, 'rb')
    }

    try:
        response = requests.post("http://localhost:8000/predict", files=files)

        print(f"Status Code: {response.status_code}")

        if response.status_code == 200:
            result = response.json()
            print(f"\nPrediction Results:")
            print(f"  DR Stage: {result['dr_stage']}")
            print(f"  Confidence: {result['confidence']:.4f}")
            print(f"  Heatmap URL: {result.get('heatmap_url', 'N/A')}")
            print(f"  Timestamp: {result['timestamp']}")
            return True
        else:
            print(f"Error: {response.json()}")
            return False

    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        for file in files.values():
            file.close()


def main():
    """Run all tests"""
    print("\n" + "="*50)
    print("X-EyeNet API Test Suite")
    print("="*50)
    print("\nMake sure the server is running:")
    print("  uvicorn main:app --reload")
    print()

    health_passed = test_health_endpoint()

    print("\n\nTo test the prediction endpoint, provide image paths:")
    print("  python test_api.py <fundus_image_path> <external_image_path>")

    if health_passed:
        print("\n[OK] Health check passed!")
    else:
        print("\n[FAIL] Health check failed!")


if __name__ == "__main__":
    import sys

    if len(sys.argv) == 3:
        fundus_path = sys.argv[1]
        external_path = sys.argv[2]

        main()
        test_predict_endpoint(fundus_path, external_path)
    else:
        main()
