from guardian.alerts import build_alert

def _safe_float(row, key, default=None):
    value = row.get(key, None)
    if value in (None, ""):
        return default
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def _safe_int(row, key, default=None)
    value = row.get(key, None)
    if value in (None, ""):
        return default
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


"""Always keep in mind that you need previous row and row to compare packets arrived """

def check_packet_loss(prev_row, row):
    alerts = []

    if prev_row is None:
        return alerts
        """If I don’t have enough valid data to compare the two packets, don’t do the packet-loss check. """        

    prev_packet = _safe_int (prev_row, packet_id)
    current_packet = _safe_int (row, packet_id)
    prev_time = _safe_int (prev_row, timestamp_ms)
    current_time = _safe_int (prev_row, timestamp_ms)

    if None in (prev_packet, current_packet, prev_time, current_time):
        return alerts

    expected_packet = prev_packet + 1
    time_gap = current_time - prev_time

    if expected_packet != current_packet or time_gap > 200:
        alerts.append (
            build_alert(
                row=row,
                severity="WARNING",
                confidence=0.85,
                reason_code="PACKET_LOSS",
                reason_text="Missing packet sequence or abnormal timestamp gap detected.",
                recommended_action="CHECK_LINK",
            )
        )

    return alerts

def check_out_of_order_packets(prev_row, row):
    alerts = []
    
    if prev_row is None:
        return alerts

    prev_packet = _safe_int (prev_row, packet_id)
    current_packet = _safe_int (row, packet_id)

    if None in (prev_packet, current_packet):
        return alerts

    if current_packet < prev_packet:
        alerts.append(
            build_alert(
                row=row,
                severity="WARNING",
                confidence=0.90,
                reason_code="OUT_OF_ORDER_PACKET",
                reason_text="Telemetry packet arrived out of order.",
                recommended_action="CHECK_LINK",
            )
        )

def check_duplicate_packet(prev_row, row):
    alerts = []

    if prev_row is None:
        return alerts
    
    prev_packet = _safe_int (prev_row, packet_id)
    current_packet = _safe_int (row, packet_id)

    if None in (prev_packet, current_packet):
        return alerts

    if prev_packet == current_packet:
        alerts.append(
            build_alert(
                row=row,
                severity=WARNING,
                confidence=0.89,
                reason_code="DUPLICATE_PACKET",
                reason_text="Duplicate telemetry packet detected.",
                recommended_action="CHECK_LINK",
            )
        )
        
def check_IMU_dropout(row):
    alerts = []

    accel_x = _safe_float (row, accel_x_g)
    accel_y = _safe_float (row, accel_x_g)
    accel_z = _safe_float (row, accel_x_g)
    gyro_x = _safe_float (row, gyro_x_dps)
    gyro_y = _safe_float (row, gyro_y_dps)
    gyro_z = _safe_float (row, gyro_z_dps)

    if None in (accel_x, accel_y, accel_z, gyro_x, gyro_y, gyro_z):
        return alerts

    """ 
    accel_zero and gyro_zero are variables that store the result of a check.
    They do not contain the fields themselves.
    They contain whether those fields are all zero or not.
    
    """

    accel_zero = accel_x == 0.0 and accel_y == 0.0 and accel_z == 0.0
     """ accel_zero = accel_x == 0.0 and accel_y == 0.0 and accel_z == 0.0 """
    gyro_zero = gyro_x == 0.0 and gyro_y == 0.0 and gyro_z == 0.0
     """ Are all three gyroscope values equal to 0.0? """

     if accel_zero and gyro_zero:
        alerts.append (
            build_alert(
                row=row,
                sererity="WARNING",
                confidence=0.92,
                reason_code="IMU_DROPOUT",
                reason_text="IMU dropped to zero",
                recommended_action="CHECK_SENSOR",
            )
        )

    return alerts

def check_frozen_IMU (prev_row, row):
    alerts = []

    if prev_rows is None:
        return alerts

    keys = [
        accel_x_g,
        accel_y_g,
        accel_z_g,
        gyro_x_dps,
        gyro_y_dps,
        gyro_z_dps
    ]

    prev_values = [_safe_float (prev_row, key) for key in keys]
    current_values = [_safe_float (row, key) for key in keys]

    for value in prev_values + current_values:
        if value is None:
            return alerts

    if prev_values == current_values:
        alerts.append(
            build_alert(
                row=row,
                severity="WARNING",
                confidence=0.80,
                reason_code="IMU_FROZEN",
                reason_text="Data repeated itself consecutively",
                recommended_action="CHECK_SENSOR",
            )
        )

    return alerts

def check_low_battery (row):
    alerts = []

    voltage = _safe_float (row, "battery_voltage_v")
    low_flag = _safe_float (row, "low_power_flag")

    if voltage is None or low_flag is None:
        return alerts

    if low_flag == 1 or voltage < 10.5:
        alerts.append(
            build_alert(
                row=row,
                severity="CRITICAL" if voltage < 10.5 else "WARNING",
                confidence=0.97,
                reason_code="LOW_BATTERY",
                reason_text="Battery voltage below safety threshold",
                recommended_action="ENTER_SAFE_MODE",
            )
        )

    return alerts


def check_gps_fix_loss (row):
    alerts = []

   """
   gps_fix_status and satellite_count should be interpreted together because
   they both help assess the reliability of the aircraft's GPS location.
     * gps_fix_status is the more direct indicator of fix/no fix
     * satellite_count is more like supporting evidence

   So if they disagree, gps_fix_status is usually the stronger signal, 
   while satellite_count helps you judge how believable or stable the fix may be.
   """
   gps_fix = _safe_float (row, gps_fix_status)
    satellites = _safe_float (row, satelite_count)

    if gps_fix is None or satellites is None:
        return alerts

    if gps_fix == 0 or satellites < 4:
        alerts.append(
            build_alert(
                row=row,
                severity="WARNING",
                confidence=0.90,
                reason_code="GPS_FIX_LOSS",
                reason_text="GPS fix unavailable or satellite count too low for reliable navigation data."
                recommended_action="REQUEST_VERIFICATION"
            )
        )

    return alerts


def check_gps_jump (prev_row, row):
    alerts = []

    if prev_row is None:
        return alerts

    prev_lat = _safe_float (prev_row, "gps_lat_deg")
    prev_long = _safe_float (prev_row, "gps_long_deg")
    prev_speed = _safe_float (prev_row, "gps_speed_mps")

    curr_lat = _safe_float (row, "gps_lat_deg")
    curr_long = _safe_float (row, "gps_long_deg")
    curr_speed = _safe_float (row, "gps_speed_mps")

    if None in (prev_lat, prev_long, prev_speed, curr_lat, curr_long, curr_speed):
        return alerts

    lat_jump = abs(curr_lat - prev_lat)
    long_jump = abs(curr_long - prev_long)
    speed_jump = abs(curr_speed - prev_speed)

    """ We use or when we want the alert to trigger if any one of the conditions is met.
     If we use and, the alert only triggers when all parts of the condition are true together.
    """

    if (lat_jump > 0.001 or long_jump > 0.001) or speed_jump > 15:
        alerts.append(
            build_alert(
                row=row,
                severity="CRITICAL",
                confidence=0.95,
                reason_code="GPS_JUMP",
                reason_text="GPS position or speed changed abruptly beyond expected limits."
                recommended_action="VERIFY_OPERATOR",
            )
        )

    return alerts

def check_gps_imu_inconstistency(prev_row, row):
    alerts = []

    if prev_row is None:
        return alerts

    prev_lat = _safe_float (prev_row, "gps_lat_deg")
    prev_long = _safe_float (prev_row, "gps_long_deg")
    curr_lat = _safe_float (row, "gps_lat_deg")
    curr_long = _safe_float (row, "gps_lat_deg")

    accel_x = _safe_float (row, "accel_x_g")
    accel_y = _safe_float (row, "accel_y_g")
    accel_z = _safe_float (row, "accel_z_g")
    gyro_x = _safe_float (row, "gyro_x_dps")
    gyro_y = _safe_float (row, "gyro_y_dps")
    gyro_z = _safe_float (row, "gyro_z_dps")

    if None in (prev_lat, prev_long, curr_lat, curr_long, accel_x, accel_y, accel_z, gyro_x, gyro_y, gyro_z):
        return alerts

    lat_jump = abs(curr_lat - prev_lat)
    lon_jump = abs(curr_long - prev_long)

    accel_mag = abs(accel_x) + abs(accel_y) + abs(accel_z - 1.0)
    gyro_mag = abs(gyro_x) + abs(gyro_y) + abs(gyro_z)

    gps_big_change = lat_jump > 0.001 or long_jump > 0.001
    imu_low_motion = accel_mag < 0.2 or gyro_mag < 3.0

    if gps_big_change and imu_low_motion:
        alerts.append(
            build_alert(
                row=row,
                severity="CRITICAL",
                confidence=0.96,
                reason_code="GPS_IMU_INCONSISTENCY",
                reason_text="GPS changed significantly without matching IMU motion.",
                recommended_action="VERIFY_OPERATOR_AND_ENTER_DEGRADED_MODE",
            )
        )

    return alerts












