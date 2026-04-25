from ultralytics import YOLO
import cv2 as cv
import supervision as sv

def main():
    model = YOLO("../learn_yolo/yolo_weights/yolov8l.pt")

    box_annotator = sv.BoxAnnotator(thickness=2)
    label_annotator = sv.LabelAnnotator()

    for result in model.track(
        source=0,
        stream=True,
        persist=True,
        tracker="bytetrack.yaml"
    ):
        frame = result.orig_img

        detections = sv.Detections.from_ultralytics(result)

        labels = []
        for i in range(len(detections)):
            class_id = detections.class_id[i]
            confidence = detections.confidence[i]

            if detections.tracker_id is not None:
                tracker_id = detections.tracker_id[i]
                label = f"ID:{tracker_id} {model.names[int(class_id)]} {confidence:.2f}"
            else:
                label = f"{model.names[int(class_id)]} {confidence:.2f}"

            labels.append(label)

        frame = box_annotator.annotate(scene=frame, detections=detections)
        frame = label_annotator.annotate(scene=frame, detections=detections, labels=labels)

        cv.imshow("YOLOv8 Tracking", frame)

        if cv.waitKey(1) == 27:
            break

    cv.destroyAllWindows()

if __name__ == '__main__':
    main()
