import cv2
from random import randint

# Tracker type (you can change: KCF, MOSSE, CSRT, etc.)
desired_tracker = "CSRT"

# Create MultiTracker (LEGACY)
multi_tracker = cv2.legacy.MultiTracker_create()

# ROI settings
from_center = False
show_cross_hair = False


def generate_tracker(tracker_type):
    if tracker_type == "BOOSTING":
        return cv2.legacy.TrackerBoosting_create()
    elif tracker_type == "MIL":
        return cv2.legacy.TrackerMIL_create()
    elif tracker_type == "KCF":
        return cv2.legacy.TrackerKCF_create()
    elif tracker_type == "TLD":
        return cv2.legacy.TrackerTLD_create()
    elif tracker_type == "MEDIANFLOW":
        return cv2.legacy.TrackerMedianFlow_create()
    elif tracker_type == "GOTURN":
        return cv2.legacy.TrackerGOTURN_create()
    elif tracker_type == "MOSSE":
        return cv2.legacy.TrackerMOSSE_create()
    elif tracker_type == "CSRT":
        return cv2.legacy.TrackerCSRT_create()
    else:
        print("Invalid tracker type")
        return None


def main():
    cap = cv2.VideoCapture(0)

    success, frame = cap.read()
    if not success:
        print("Error: Cannot read video")
        return

    bbox_list = []
    colors = []

    print("Draw bounding boxes and press ENTER. Press 'q' when done.\n")

    # Select multiple ROIs
    while True:
        bbox = cv2.selectROI("MultiTracker", frame, from_center, show_cross_hair)
        bbox_list.append(bbox)

        color = (randint(0, 255), randint(0, 255), randint(0, 255))
        colors.append(color)

        print("Press 'q' to start tracking or any key to add more boxes")

        key = cv2.waitKey(0) & 0xFF
        if key == ord("q"):
            break

    cv2.destroyAllWindows()

    print("Tracking started...\n")

    # Add trackers
    for bbox in bbox_list:
        tracker = generate_tracker(desired_tracker)
        multi_tracker.add(tracker, frame, bbox)

    # Start tracking loop
    while True:
        success, frame = cap.read()
        if not success:
            break

        success, boxes = multi_tracker.update(frame)

        for i, box in enumerate(boxes):
            x, y, w, h = [int(v) for v in box]
            cv2.rectangle(frame, (x, y), (x + w, y + h), colors[i], 2)
            cv2.putText(
                frame,
                f"ID {i}",
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                colors[i],
                2,
            )

        cv2.imshow("Tracking", frame)

        if cv2.waitKey(1) & 0xFF == 27:  # ESC to exit
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()


