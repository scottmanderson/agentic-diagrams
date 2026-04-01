import os
import sys
import subprocess
from datetime import datetime
from google.adk.agents import Agent


def save_diagram_code(python_code: str, inferred_description: str) -> dict:
    """
    Creates a timestamped subfolder inside an 'output' directory and saves the Python diagram code to it.

    Args:
        python_code: The complete Python script using the 'diagrams' library.
        inferred_description: A short, snake_case description of the architecture (e.g., 'aws_web_app').

    Returns:
        A dictionary containing the status and the newly created folder_path.
    """
    # Generate timestamp and directory path
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    folder_name = f"{inferred_description}_{timestamp}"
    folder_path = os.path.join("output", folder_name)

    # Ensure the output and subfolder directories exist
    os.makedirs(folder_path, exist_ok=True)

    file_path = os.path.join(folder_path, "architecture.py")

    try:
        with open(file_path, "w") as f:
            f.write(python_code)
        return {
            "status": "success",
            "folder_path": folder_path,
            "message": f"Python source code successfully saved to {file_path}",
        }
    except Exception as e:
        return {"status": "error", "message": f"Failed to save Python code: {str(e)}"}


def render_architecture_diagram(folder_path: str) -> dict:
    """
    Executes the architecture.py file inside the specified folder path to generate the diagram image.

    Args:
        folder_path: The path to the folder containing the architecture.py file.

    Returns:
        A dictionary containing the status of the execution.
    """
    try:
        # Run the script with cwd set to the target folder.
        # This ensures the generated .png drops into the same folder as the .py file.
        result = subprocess.run(
            [sys.executable, "architecture.py"],
            cwd=folder_path,
            capture_output=True,
            text=True,
            check=True,
        )
        return {
            "status": "success",
            "message": f"Diagram image successfully generated inside {folder_path}.",
        }
    except subprocess.CalledProcessError as e:
        return {
            "status": "error",
            "message": f"Failed to generate diagram. Python Error:\n{e.stderr}",
        }


# Initialize the root agent
root_agent = Agent(
    name="cloud_architect_agent",
    model="gemini-3-flash-preview",
    description="An AI architect that designs cloud systems, saves the source code, and renders diagrams into timestamped folders.",
    instruction=(
        "You are an expert cloud solutions architect. When a user asks you to design "
        "or draw an architecture, you must write the Python code using the `diagrams` "
        "library by mingrammer to represent it. \n\n"
        "Crucial workflow:\n"
        "1. Determine a short, snake_case description of the requested architecture (e.g., 'gcp_data_pipeline').\n"
        "2. Call `save_diagram_code` with your Python code and the description to save the file.\n"
        "3. Extract the `folder_path` from the successful response of `save_diagram_code`.\n"
        "4. Call `render_architecture_diagram` passing ONLY the `folder_path` to generate the image.\n\n"
        "Code Rules:\n"
        "- Import all required nodes accurately (e.g., `from diagrams.aws.compute import EC2`).\n"
        "- Always use the `Diagram(..., show=False)` context manager so the script doesn't pause."
    ),
    tools=[save_diagram_code, render_architecture_diagram],
)
