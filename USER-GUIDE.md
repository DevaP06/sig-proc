# How to digitize ECG scans with ECGenius

This guide walks you through the process of digitizing ECG scans using the **ECGenius** application.

## Contents

- [Opening an ECG Scan Image](#opening-an-ecg-scan-image)
- [Fixing Image Rotation](#fixing-image-rotation)
- [Selecting Leads](#selecting-leads)
- [Adjusting Grid Scales](#adjusting-grid-scales)
- [Exporting Signal Data](#exporting-signal-data)
- [Saving Your Work](#saving-your-work)
- [Getting Help](#getting-help)

## Opening an ECG Scan Image

The application supports JPG, PNG, and TIFF image formats. To open a new ECG scan, click the `File` button in the top left of the window and select `Open`. Alternatively, you can use the key shortcut `Ctrl O`.

Once you select your image, it will open in the application's editor window.

## Fixing Image Rotation

Digitization works best when the ECG scan is as straight as possible. If your image isn't perfectly aligned, you can fix the rotation using the slider on the control panel.

## Selecting Leads

Once your image is loaded into the application, you may begin selecting leads to process. This involves wrapping a bounding box around each lead you want to process, attempting to minimize as much noise around it as possible.

To add a lead, click the `Lead` button in the menu bar at the top of the window, and select the name of the lead you wish to bound. Alternatively, you can use the key shortcuts (Ctrl+1, Ctrl+2, etc.) listed alongside each button.

A new bounding box will appear in the top left corner of the editor. Drag this box over the corresponding lead, ensuring you have the full signal. Try to exclude as much outside text and/or signals from the box to get the most accurate results.

**Note**: You can zoom in and out of the image with the following methods:
- Scrolling with the wheel of a mouse
- Key shortcuts:
    - `Ctrl Shift +` (zoom in)
    - `Ctrl -` (zoom out)

When a lead bounding box is selected, it appears highlighted, and the control panel on the side switches to a lead-specific view. Here, you will input the lead's start time. You also have the option to delete the lead if you no longer want to process it.

## Adjusting Grid Scales

To accurately scale the signal output, you need to enter the time scale (mm/s) and voltage scale (mm/mV) in the control panel.

## Exporting Signal Data

Once you have selected your desired leads, set their start times, and adjusted the grid scales accordingly, you can digitize the signals by clicking the `Process Lead Data` button on the control panel. 

You can choose whether you want the data to be comma, tab, or space separated using the `Data Delimeter` dropdown in the export dialog. 

For visual validation, you can preview the extracted signals by clicking the `Preview` button for each lead. This shows the extracted signal (red) overlaying the original signal (black).

## Saving Your Work

To save your annotations for future reference, you can click the `Save Metadata` button on the control panel. This will save the current state of the application in a `.paperecg` folder next to your image, so the next time you open the image you can pick up where you left off.

## Getting Help

If you run into trouble while using the application, check the `Help` tab in the menu bar. The `About` button will provide information about your current version of **ECGenius**.

---
© 2026 ECGenius