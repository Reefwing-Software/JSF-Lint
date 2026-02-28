#ifndef CLEAN_EXAMPLE_H
#define CLEAN_EXAMPLE_H

// clean.cpp
// Test fixture: this file shall produce zero linter violations.

#include <cstdint>

// Named constants instead of magic numbers
constexpr int32_t  SENSOR_OFFSET     = 128;
constexpr uint16_t MAX_SAMPLES       = 512;
constexpr float    THRESHOLD_VOLTAGE = 3.3F;
constexpr uint8_t  CHANNEL_COUNT     = 4;

enum class Status : uint8_t {
    ok    = 0,
    error = 1
};

struct SampleBuffer {
    int32_t  data[MAX_SAMPLES];
    uint16_t count;
    uint8_t  channel;
};

class SensorDriver {
public:
    explicit SensorDriver(uint8_t channel);

    // Read a calibrated sample from the ADC.
    int32_t read_calibrated() const;

    // Reset the driver state.
    void reset();

    // Query driver status.
    Status status() const;

private:
    uint8_t  channel_;
    Status   status_;
    int32_t  offset_;

    // Apply calibration offset to a raw reading.
    int32_t apply_offset(int32_t raw) const;
};

// Short function with fixed-width types and named constants.
inline int32_t clamp_sample(int32_t value, int32_t low, int32_t high)
{
    if (value < low) {
        value = low;
    } else if (value > high) {
        value = high;
    }
    return value;
}

// Function using a for loop with integer counter.
inline Status fill_buffer(SampleBuffer& buf, const SensorDriver& driver)
{
    for (uint16_t i = 0; i < MAX_SAMPLES; ++i) {
        buf.data[i] = driver.read_calibrated();
    }
    buf.count = MAX_SAMPLES;
    return Status::ok;
}

// Switch with default case.
inline const char* status_to_string(Status s)
{
    switch (s) {
        case Status::ok:
            return "OK";
        case Status::error:
            return "ERROR";
        default:
            return "UNKNOWN";
    }
}

#endif // CLEAN_EXAMPLE_H
