# elevation-mask-estimator
A quick and hacky way to estimate how much of the sky you antenna can see

## Setup

Install the required python packages using pip:
```bash
pip install -r requirements.txt
```

## How to use

Run the program:
```bash
python main.py
```

In the program click on the points defining the bounding box of the perimeter that will block the antennas view of the sky.

The program has a few hotkeys, pressing them does different things:

### "r" - Reset
Resets everything (hopefully)

### "d" - Debug
Enter/exit Debug mode showing a lot of extra stuff

### "e" - Edit
Enter/exit edit mode, allowing you to edit already placed points, and height of lines simply by clicking them

Clicking a point will select it, and the next click will move the point to that location.
> [!CAUTION]
> Moving a point currently resets all line heights to 0

Clicking (the middle of) a line will open a prompt to enter the height of the line (in meters)
> [!IMPORTANT]
> All numbers the user can be asked to enter are float formatted in the following way: `xx.yyy` with however many digits before or after the decimal point

### "a" - Antenna Placement
Enter/exit Antenna placement mode, placing the antenna at the next clicked location.
The program will automatically exit antenna placement mode

### "z" - Set Scaling
Enter/exit scaling mode
Clicking adds a new scaling point or replaces the oldest, if two are already placed.
Whenever a second scaling point is placed, you will be prompted to enter the real-world distance (in meters) between the points.
> [!TIP]
> The more precise this is, the better the accuracy of the elevation mask will be :)

### "s" - Save Outline
Saves the current antenna, points and lines (including their heights) the following files:
- `corners.txt`
- `lines.txt`
- `antenna.txt`

> [!TIP]
> The height of multiple lines can easily be set by saving, editing the heights in file and then loading

### "l" - Load Outline
Loads antenna, points and lines from the following files:
- `corners.txt`
- `lines.txt`
- `antenna.txt`

### "c" - Calculate Elevation Mask
Calculates and plots elevation mask based on the entered data.
A csv file containing the data is exported, as well as a basic polar plot
