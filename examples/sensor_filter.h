#ifndef SENSOR_FILTER_H
#define SENSOR_FILTER_H

// sensor_filter.h
// Low-pass filter for embedded sensor preprocessing.

#include <cstdint>

// Filter configuration constants
constexpr uint8_t  FILTER_ORDER       = 4;
constexpr float    DEFAULT_ALPHA      = 0.25F;
constexpr uint16_t MAX_SAMPLE_RATE_HZ = 1000;

// Fixed-point scaling factor
constexpr int32_t FP_SCALE = 1024;

enum class FilterState : uint8_t {
    uninitialized = 0,
    ready         = 1,
    running       = 2,
    error         = 3
};

struct FilterConfig {
    float    alpha;
    uint16_t sample_rate_hz;
    uint8_t  order;
};

class SensorFilter {
public:
    explicit SensorFilter(const FilterConfig& config);

    // Process a single sample through the filter pipeline.
    // Returns the filtered output value.
    int32_t update(int32_t raw_sample);

    // Reset the filter state to initial conditions.
    void reset();

    // Accessors
    FilterState state() const;
    int32_t     last_output() const;

private:
    FilterConfig config_;
    FilterState  state_;
    int32_t      history_[FILTER_ORDER];
    int32_t      output_;
    uint8_t      write_index_;

    // Apply the low-pass coefficient to a single tap.
    int32_t apply_coefficient(int32_t sample, int32_t prev) const;
};

#endif // SENSOR_FILTER_H
