from ultralytics import YOLO
import cv2


# =====================================================
# LOAD MODEL
# =====================================================

model = YOLO("models/real_model.pt")


# =====================================================
# FLOW SETTINGS
# =====================================================

SLOW_RATE = 20
FAST_RATE = 100

NO_FLOW_TIME = 3

ANOMALY_CHANGE = 0.50


# =====================================================
# COUNT DROPS
# =====================================================

def count_drops(video_path):

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        return None

    # =================================================
    # VIDEO FPS
    # =================================================

    fps = cap.get(cv2.CAP_PROP_FPS)

    if fps <= 0:
        cap.release()
        return None


    # =================================================
    # DROP COUNTING VARIABLES
    # =================================================

    drop_count = 0
    drop_visible = False

    frame_number = 0

    last_count_time = -1

    COOLDOWN_SECONDS = 0.15
    EMPTY_FRAMES_TO_RESET = 3

    no_detection_frames = 0


    # =================================================
    # DRIP RATE VARIABLES
    # =================================================

    drop_times = []

    WINDOW_DROPS = 5

    drops_per_minute = 0.0


    # =================================================
    # RATE HISTORY
    # =================================================

    rate_history = []


    # =================================================
    # PROCESS VIDEO
    # =================================================

    while True:

        success, frame = cap.read()

        if not success:
            break


        # ---------------------------------------------
        # VIDEO TIME
        # ---------------------------------------------

        current_time = frame_number / fps


        # ---------------------------------------------
        # YOLO DETECTION
        # ---------------------------------------------

        results = model(
            frame,
            conf=0.45,
            verbose=False
        )

        detected = len(results[0].boxes) > 0


        # =================================================
        # DROP COUNTING LOGIC
        # =================================================

        if detected:

            no_detection_frames = 0


            # Check if this is a new drop
            if not drop_visible:

                time_since_last_count = (
                    current_time - last_count_time
                )


                # Cooldown protection
                if time_since_last_count >= COOLDOWN_SECONDS:


                    # ---------------------------------
                    # NEW DROP
                    # ---------------------------------

                    drop_count += 1

                    last_count_time = current_time

                    drop_times.append(current_time)


                    # ---------------------------------
                    # CALCULATE DRIP RATE
                    # ---------------------------------

                    if len(drop_times) >= 2:

                        recent_drops = (
                            drop_times[-WINDOW_DROPS:]
                        )

                        number_of_intervals = (
                            len(recent_drops) - 1
                        )

                        time_taken = (
                            recent_drops[-1]
                            - recent_drops[0]
                        )


                        if time_taken > 0:

                            drops_per_minute = (
                                number_of_intervals
                                / time_taken
                            ) * 60


                            # ---------------------------------
                            # SAVE ONLY VALID RATE
                            # ---------------------------------

                            rate_history.append({
                                "time": round(
                                    current_time,
                                    2
                                ),

                                "rate": round(
                                    drops_per_minute,
                                    2
                                )
                            })


                    # ---------------------------------
                    # PRINT INFORMATION
                    # ---------------------------------

                    print(
                        f"NEW DROP! "
                        f"Total = {drop_count}, "
                        f"Time = {current_time:.2f}s, "
                        f"Rate = "
                        f"{drops_per_minute:.2f} drops/min"
                    )


                # Mark drop as visible
                drop_visible = True


        else:

            # =================================================
            # NO DETECTION
            # =================================================

            no_detection_frames += 1


            if (
                no_detection_frames
                >= EMPTY_FRAMES_TO_RESET
            ):

                drop_visible = False


        # Move to next frame
        frame_number += 1


    # =================================================
    # CLOSE VIDEO
    # =================================================

    cap.release()


    # =================================================
    # FLOW STATUS
    # =================================================

    flow_status = "No Flow"


    if len(drop_times) > 0:

        last_drop_time = drop_times[-1]

        time_since_last_drop = (
            current_time - last_drop_time
        )

    else:

        time_since_last_drop = current_time


    # =================================================
    # NO FLOW
    # =================================================

    if time_since_last_drop >= NO_FLOW_TIME:

        flow_status = "No Flow"


    # =================================================
    # FLOW SPEED
    # =================================================

    elif drops_per_minute > 0:

        if drops_per_minute < SLOW_RATE:

            flow_status = "Slow Flow"

        elif drops_per_minute > FAST_RATE:

            flow_status = "Fast Flow"

        else:

            flow_status = "Normal Flow"


    # =================================================
    # ANOMALY DETECTION
    # =================================================

    anomaly = False


    if len(drop_times) >= 4:

        intervals = []


        for i in range(1, len(drop_times)):

            interval = (
                drop_times[i]
                - drop_times[i - 1]
            )

            intervals.append(interval)


        # ---------------------------------------------
        # AVERAGE INTERVAL
        # ---------------------------------------------

        average_interval = (
            sum(intervals)
            / len(intervals)
        )


        # ---------------------------------------------
        # LAST INTERVAL
        # ---------------------------------------------

        recent_interval = intervals[-1]


        # ---------------------------------------------
        # CHECK CHANGE
        # ---------------------------------------------

        if average_interval > 0:

            change = abs(
                recent_interval
                - average_interval
            ) / average_interval


            if change > ANOMALY_CHANGE:

                anomaly = True


    # =================================================
    # ANOMALY STATUS
    # =================================================

    if anomaly:

        anomaly_status = "Anomaly Detected"

    else:

        anomaly_status = "No Anomaly"


    # =================================================
    # RETURN RESULT
    # =================================================

    return {

        "drop_count": drop_count,

        "drip_rate": round(
            drops_per_minute,
            2
        ),

        "flow_status": flow_status,

        "anomaly": anomaly,

        "anomaly_status": anomaly_status,

        "rate_history": rate_history
    }