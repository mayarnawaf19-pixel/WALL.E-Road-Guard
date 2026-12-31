\# WALL.E – Road Guard | Simulation Module



\## Overview



The Simulation Module is a core component of the WALL.E – Road Guard project. It provides a simulated road environment for developing, testing, and evaluating the system's road-hazard detection and intelligent driving capabilities.



The module combines a Webots simulation environment, Python-based controllers, AI model integration, Reinforcement Learning components, and a monitoring dashboard.



\## Technologies Used



\- \*\*Webots:\*\* 3D robotics and road environment simulation.

\- \*\*Python:\*\* Simulation controllers and system logic.

\- \*\*YOLO:\*\* AI-based object detection model integration.

\- \*\*Reinforcement Learning:\*\* Intelligent decision-making policy.

\- \*\*HTML, CSS, JavaScript:\*\* Web-based monitoring dashboard.

\- \*\*CSV and JSON:\*\* Detection records and live simulation data.



\## Project Structure



```text

road\_guard/

│

├── controllers/

│   ├── collect/

│   │   └── collect.py

│   │

│   └── my\_controller/

│       ├── my\_controller.py

│       ├── rl\_policy.py

│       ├── best.pt

│       ├── best\_real.pt

│       └── model\_weights.h

│

├── data/

│   ├── detections.csv

│   ├── live.json

│   ├── live.png

│   ├── manhole\_\*.png

│   └── pothole\_\*.png

│

├── sim\_dataset/

│   ├── images/

│   │   ├── train/

│   │   └── val/

│   ├── labels/

│   │   ├── train/

│   │   └── val/

│   └── data.yaml

│

├── textures/

│

├── worlds/

│   ├── road\_guard.wbt

│   └── collect.wbt

│

├── WALLE\_Dashboard/

│   ├── index.html

│   ├── script.js

│   └── style.css

│

├── dashboard.py

└── requirements.txt

```



\## Main Components



\### 1. Webots Simulation Environment



The `worlds/` directory contains the Webots simulation environments:



\- `road\_guard.wbt`: Main road simulation environment.

\- `collect.wbt`: Environment used for data collection.



The `textures/` directory contains visual assets used in the simulated environment.



\### 2. Simulation Controllers



The `controllers/` directory contains Python scripts responsible for simulation control.



\- `collect.py`: Data collection controller.

\- `my\_controller.py`: Main simulation controller.

\- `rl\_policy.py`: Reinforcement Learning policy implementation.



\### 3. AI Model Integration



The `my\_controller/` directory contains trained model files used by the system:



\- `best.pt`

\- `best\_real.pt`

\- `model\_weights.h`



These files support the integration of AI models into the simulation and detection pipeline.



\### 4. Simulation Dataset



The `sim\_dataset/` directory contains image data and corresponding annotation files organized into training and validation sets.



\- `images/train`: Training images.

\- `images/val`: Validation images.

\- `labels/train`: Training annotations.

\- `labels/val`: Validation annotations.

\- `data.yaml`: Dataset configuration.



\### 5. Detection Data



The `data/` directory stores detection-related outputs and visual samples, including:



\- Detection records in CSV format.

\- Live simulation data in JSON format.

\- Images representing detected road hazards, including potholes and manholes.



\### 6. Monitoring Dashboard



The project includes a web dashboard built using HTML, CSS, and JavaScript.



It provides a visual interface for presenting simulation-related information and detection data.



Files:

\- `index.html`

\- `style.css`

\- `script.js`



The Python dashboard component is located in `dashboard.py`.



\## Setup and Requirements



1\. Install Python.

2\. Install the required Python dependencies:



```bash

pip install -r requirements.txt

```



3\. Install Webots.

4\. Open the main simulation world:



```text

worlds/road\_guard.wbt

```



5\. Configure the appropriate controller in Webots.

6\. Run the simulation and inspect the generated data and dashboard outputs.



\## Module Contribution



This module brings together the simulation environment, controller implementation, AI model integration, dataset organization, and monitoring interface to support the development and testing of the WALL.E Road Guard system.



\---



\*\*Project:\*\* WALL.E – Road Guard  

\*\*Module:\*\* Simulation  

\*\*Repository:\*\* \[WALL.E-Road-Guard](https://github.com/mayarnawaf19-pixel/WALL.E-Road-Guard)

